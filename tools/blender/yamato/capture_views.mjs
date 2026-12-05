#!/usr/bin/env node
/** 用无头 Chrome 截取大和号展项的指定机位，供前后对照板使用。
 *
 * 用法（在仓库根目录）：
 *
 *     node tools/blender/yamato/capture_views.mjs --views full,side,stern --out /tmp/yamato-shots
 *     node tools/blender/yamato/capture_views.mjs --views full --out /tmp/yamato-old --model /tmp/yamato-old.glb
 *
 * 要点：
 *   - 用 Emulation.setEmulatedMedia 把 prefers-reduced-motion 设为 reduce，
 *     展项的 running 标志因此为 false，航行时间停在 t=0，两次截图的
 *     海况、光照和航行时刻完全一致。
 *   - 用 Fetch 域拦截 runtime/yamato/yamato.glb 的请求，换成 --model 指定的文件，
 *     从而在同一页面、同一机位下比较两个模型。
 *   - 只截 canvas 元素，几何由元素自身的包围盒给出，页面其余部分不进入图板。
 *
 * 依赖：Node 18 以上的全局 WebSocket，以及本机的 Google Chrome。
 */
import {spawn} from 'node:child_process';
import {createServer} from 'node:net';
import {mkdir, writeFile} from 'node:fs/promises';
import {resolve} from 'node:path';

const CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const GLB_PATTERN = '*runtime/yamato/yamato.glb*';

function parseArgs(argv) {
  const args = {views: [], out: '/tmp/yamato-shots', base: 'http://127.0.0.1:8023/yamato.html',
                model: '', width: 1920, height: 1400, timeout: 120000};
  for (let i = 0; i < argv.length; i += 1) {
    const key = argv[i];
    const value = argv[i + 1];
    if (key === '--views') args.views = value.split(',').map((v) => v.trim()).filter(Boolean);
    else if (key === '--out') args.out = value;
    else if (key === '--base') args.base = value;
    else if (key === '--model') args.model = value;
    else if (key === '--width') args.width = Number(value);
    else if (key === '--height') args.height = Number(value);
    else if (key === '--timeout') args.timeout = Number(value);
    else throw new Error(`未知参数：${key}`);
    i += 1;
  }
  if (!args.views.length) throw new Error('需要 --views 指定机位，例如 --views full,side。');
  return args;
}

function freePort() {
  return new Promise((done, fail) => {
    const server = createServer();
    server.on('error', fail);
    server.listen(0, '127.0.0.1', () => {
      const {port} = server.address();
      server.close(() => done(port));
    });
  });
}

async function waitForJson(url, timeout) {
  const deadline = Date.now() + timeout;
  while (Date.now() < deadline) {
    try {
      const response = await fetch(url);
      if (response.ok) return response.json();
    } catch (error) { /* 浏览器还没起来 */ }
    await new Promise((done) => setTimeout(done, 200));
  }
  throw new Error(`等待 ${url} 超时`);
}

class CDP {
  constructor(socket) {
    this.socket = socket;
    this.nextId = 0;
    this.pending = new Map();
    this.handlers = new Map();
    socket.addEventListener('message', (event) => {
      const message = JSON.parse(event.data);
      if (message.id !== undefined) {
        const entry = this.pending.get(message.id);
        if (!entry) return;
        this.pending.delete(message.id);
        if (message.error) entry.reject(new Error(JSON.stringify(message.error)));
        else entry.resolve(message.result);
        return;
      }
      for (const handler of this.handlers.get(message.method) || []) handler(message.params);
    });
  }

  static async connect(url) {
    const socket = new WebSocket(url);
    await new Promise((done, fail) => {
      socket.addEventListener('open', done, {once: true});
      socket.addEventListener('error', () => fail(new Error(`无法连接 ${url}`)), {once: true});
    });
    return new CDP(socket);
  }

  send(method, params = {}) {
    const id = ++this.nextId;
    this.socket.send(JSON.stringify({id, method, params}));
    return new Promise((done, fail) => this.pending.set(id, {resolve: done, reject: fail}));
  }

  on(method, handler) {
    if (!this.handlers.has(method)) this.handlers.set(method, []);
    this.handlers.get(method).push(handler);
  }

  async evaluate(expression) {
    const result = await this.send('Runtime.evaluate', {expression, awaitPromise: true, returnByValue: true});
    if (result.exceptionDetails) throw new Error(result.exceptionDetails.text || '页面脚本出错');
    return result.result.value;
  }
}

async function launchChrome(port, width, height) {
  const profile = `/tmp/yamato-capture-${process.pid}`;
  const child = spawn(CHROME, [
    '--headless=new',
    `--remote-debugging-port=${port}`,
    `--user-data-dir=${profile}`,
    '--no-first-run', '--no-default-browser-check', '--hide-scrollbars',
    '--disable-gpu', '--use-gl=angle', '--use-angle=metal', '--enable-unsafe-swiftshader',
    `--window-size=${width},${height}`,
    'about:blank',
  ], {stdio: 'ignore'});
  await waitForJson(`http://127.0.0.1:${port}/json/version`, 30000);
  return child;
}

async function pageTarget(port) {
  const targets = await waitForJson(`http://127.0.0.1:${port}/json/list`, 10000);
  const page = targets.find((target) => target.type === 'page');
  if (!page) throw new Error('浏览器里没有可用的页面标签。');
  return page.webSocketDebuggerUrl;
}

async function capture(cdp, args, view, modelBody) {
  await cdp.send('Page.navigate', {url: `${args.base}?view=${encodeURIComponent(view)}`});
  await cdp.evaluate(`new Promise((done) => {
    const started = Date.now();
    const check = () => {
      const status = document.querySelector('#status');
      if (status && status.hidden) return done(true);
      if (Date.now() - started > ${args.timeout}) return done(false);
      setTimeout(check, 120);
    };
    check();
  })`).then((ready) => {
    if (!ready) throw new Error(`${view}：模型未在超时内载入`);
  });
  // 等两帧，让停止航行后的第一帧与随后的重绘都完成。
  await cdp.evaluate(`new Promise((done) => requestAnimationFrame(() => requestAnimationFrame(() => done(true))))`);
  const rect = await cdp.evaluate(`(() => {
    const box = document.querySelector('#viewer').getBoundingClientRect();
    return {x: box.x, y: box.y, width: box.width, height: box.height};
  })()`);
  const shot = await cdp.send('Page.captureScreenshot', {
    format: 'png',
    captureBeyondViewport: false,
    clip: {x: rect.x, y: rect.y, width: rect.width, height: rect.height, scale: 1},
  });
  const file = resolve(args.out, `${view}.png`);
  await mkdir(resolve(args.out), {recursive: true});
  await writeFile(file, Buffer.from(shot.data, 'base64'));
  console.log(`${view} → ${file}  ${Math.round(rect.width)}×${Math.round(rect.height)}`);
  if (modelBody) console.log(`  （已替换模型 ${args.model}）`);
}

async function main() {
  const args = parseArgs(process.argv.slice(2));
  let modelBody = null;
  if (args.model) {
    const {readFile} = await import('node:fs/promises');
    modelBody = (await readFile(resolve(args.model))).toString('base64');
  }
  const port = await freePort();
  const chrome = await launchChrome(port, args.width, args.height);
  const cdp = await CDP.connect(await pageTarget(port));
  try {
    // 展项在 prefers-reduced-motion 为 reduce 时不启动航行，航行时间恒为 t=0。
    await cdp.send('Emulation.setEmulatedMedia', {
      features: [{name: 'prefers-reduced-motion', value: 'reduce'}],
    });
    await cdp.send('Page.enable');
    await cdp.send('Runtime.enable');
    if (modelBody) {
      await cdp.send('Fetch.enable', {patterns: [{urlPattern: GLB_PATTERN}]});
      cdp.on('Fetch.requestPaused', async ({requestId, request}) => {
        if (request.url.includes('/runtime/yamato/yamato.glb')) {
          await cdp.send('Fetch.fulfillRequest', {
            requestId,
            responseCode: 200,
            responseHeaders: [{name: 'Content-Type', value: 'model/gltf-binary'}],
            body: modelBody,
          });
          return;
        }
        await cdp.send('Fetch.continueRequest', {requestId});
      });
    }
    for (const view of args.views) {
      await capture(cdp, args, view, modelBody);
    }
  } finally {
    cdp.socket.close();
    chrome.kill();
  }
}

main().catch((error) => {
  console.error(error.message || error);
  process.exit(1);
});
