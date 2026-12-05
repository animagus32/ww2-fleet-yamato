import * as T from '../runtime/vendor/fleet-three.mjs';
import {loadOcean,EXHIBIT_SCALE,lightFleetMaterials} from './fleet-ocean.mjs';
import {atmo,setOceanLight} from './fleet-exhibit/ocean-light.js';
import {wideHeaveFollow} from './fleet-exhibit/voyage.js';
import {laneSpacing,yamatoVoyage} from './yamato-voyage.mjs';

import {exhibitAudio, gunDisplay} from './yamato-display.mjs';

const canvas = document.querySelector('#viewer');
const status = document.querySelector('#status');
const views = {
    full: {target:[0,11,19], offset:[205,84,142], whole:true,
        note:'从舰艏沿中心线向后看，两座前主炮塔逐级抬高，塔式舰桥立在第二座炮塔后方。'},
    side: {target:[0,15,0],offset:[270,3,0],whole:true,
        note:'沿甲板边缘可见舰艏的起伏。向后依次是塔式舰桥、后倾的单烟囱和三脚桅。'},
    top: {target:[0,8,0],offset:[.005,287,0],whole:true,
        note:'从上方可比较舰艏两座主炮塔与舰艉第三座的位置，以及舰桥两舷的平台层次。'},
    bow: {target:[0,9,82],offset:[44,37,51],span:87,
        note:'前甲板向舰艏逐渐抬升。两条锚链从绞盘通往锚孔，金色菊纹章位于艏柱顶端。'},
    turrets: {target:[0,11.3,40],offset:[54,37,42],span:70,
        note:'前部炮塔转向另一舷，可近看塔壳斜肩、侧梯和帆布套。二号塔顶的两座小炮随塔身转动。'},
    bridge: {target:[0,23,-14],offset:[65,25,40],span:55,
        note:'从测距仪和雷达向下看，可以辨认舰桥窗带、悬挑平台，以及烟囱两侧高低错落的防空炮座。'},
    watch: {target:[13.1,8.35,41.7],offset:[9.7,4.6,7.2],span:10.9,
        note:'两座前主炮塔之间，沙袋沿轻防空炮位围成半环。瞭望员靠舷站立，旁边的值更人员携带通信器材。'},
    stern: {target:[0,8,-103],offset:[39,33,-51],span:62,
        note:'两侧弹射架之间是下沉的作业区。吊臂沿中线收拢，甲板轨道在圆形转盘处交会。'},
    waterline: {target:[0,1.4,116],offset:[27,7.2,29],span:32,
        note:'视线贴近舰艏水线。波峰抵达时，两舷向外翻起白水，随后的浪谷让艏柱重新露出。'},
    flag: {target:[0,41.0,-40.05],offset:[9,2.1,-3.9],span:6,
        note:'三脚桅上的军舰旗沿升旗索固定。沿着旗布看，靠桅的一边保持张紧，自由端随风起伏。'},
    compare: {target:[-laneSpacing/2,7,0],offset:[178,145,68],whole:true,
        note:'近处是 1945 年的大和号，远处是 1942 年的榛名号。两舰按同一比例并航，可对照舰长、舰桥轮廓与尾流。'},
    bottom: {target:[0,-4,-83],offset:[84,-46,-77],span:124,
        note:'海面已隐藏。舰尾可见四副螺旋桨与中线前后排列的两面舵。沿舰底转向舰艏可看球鼻艏。'},
};

const audio = exhibitAudio();
const viewButtons = [...document.querySelectorAll('button[data-view]')];
for (const {dataset} of viewButtons) {
    if (dataset.note) views[dataset.view].note = dataset.note;
}

async function exhibit() {
    const renderer = new T.WebGLRenderer({canvas,antialias:true});
    renderer.setPixelRatio(Math.min(window.devicePixelRatio,1.7));
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = T.PCFSoftShadowMap;
    renderer.shadowMap.autoUpdate = false;
    const scene = new T.Scene();
    scene.background = new T.Color(0x52636b);
    const camera = new T.PerspectiveCamera(36,1,.18,15000);
    const controls = new T.OrbitControls(camera,canvas);
    controls.minDistance = 2.5;
    controls.maxDistance = 1050;
    const packed = document.querySelector('#yamato-assets');
    const assets = packed ? JSON.parse(packed.textContent) : {};
    const [model,ocean] = await Promise.all([
        new T.GLTFLoader().loadAsync(assets['yamato.glb'] ?? canvas.dataset.model ?? 'runtime/yamato/yamato.glb'),
        loadOcean(EXHIBIT_SCALE),
    ]);
    const {surface,dome,uniforms} = ocean;
    surface.renderOrder = 3;
    dome.renderOrder = 4;
    dome.material.depthTest = true;
    scene.add(dome,surface);
    lightFleetMaterials(scene,renderer,ocean);
    const light = atmo.dawn;
    setOceanLight(uniforms,light);
    scene.fog = new T.FogExp2(light.fog,.00054);
    const galleryPivots = [];
    model.scene.traverse(node => {
        if (Number.isFinite(node.userData.galleryYaw)) galleryPivots.push(node);
        if (!node.isMesh) return;
        node.castShadow = node.receiveShadow = true;
        for (const material of [].concat(node.material)) {
            if (material.map) material.map.anisotropy = 8;
        }
    });
    const voyage = yamatoVoyage(scene,ocean,model.scene,
        assets['exhaust-tile.png'] ?? 'runtime/fleet/exhibit/exhaust-tile.png',schedule);
    const key = new T.DirectionalLight(light.key,2.82);
    const sunOffset = uniforms.sunDir.value.clone().multiplyScalar(320);
    key.castShadow = true;
    Object.assign(key.shadow.camera,{left:-156,right:156,top:155,bottom:-155,near:1,far:590});
    key.shadow.camera.updateProjectionMatrix();
    key.shadow.mapSize.set(2048,2048);
    key.shadow.normalBias = .045;
    key.shadow.bias = -.00017;
    const fill = new T.DirectionalLight(light.fill,.74);
    fill.position.set(163,130,149);
    scene.add(key,key.target,fill,new T.HemisphereLight(light.hemi,light.ground,1.18));
    renderer.shadowMap.needsUpdate = true;

    const demo = gunDisplay({scene,model:model.scene,camera,canvas,audio,schedule});
    const firstGesture = () => {
        audio.unlock();
        canvas.removeEventListener('pointerup',firstGesture);
        document.querySelector('.views').removeEventListener('click',firstGesture);
    };
    canvas.addEventListener('pointerup',firstGesture);
    document.querySelector('.views').addEventListener('click',firstGesture);
    const salute = document.querySelector('#salute');
    salute.disabled = false;
    salute.addEventListener('click',() => { setView('bow'); demo.main(); });

    const query = new URLSearchParams(location.search);
    const requested = query.get('view');
    let active = query.get('compare')==='haruna' ? 'compare' : viewButtons.some(b=>b.dataset.view===requested) ? requested : 'full';
    let frame = 0, time = 0, last = null, lastPaint = -Infinity;
    let running = !matchMedia('(prefers-reduced-motion: reduce)').matches;
    const motion = document.querySelector('#voyage');
    function showMotion() {
        motion.textContent = running ? '暂停航行' : '继续航行';
        motion.setAttribute('aria-pressed',String(running));
    }
    function schedule() {
        if (!frame && !document.hidden) frame = requestAnimationFrame(draw);
    }
    motion.disabled = false;
    showMotion();
    motion.addEventListener('click',() => {
        running = !running;
        last = null;
        showMotion();
        schedule();
    });
    document.addEventListener('visibilitychange',() => {
        if (document.hidden) {
            cancelAnimationFrame(frame);
            frame = 0;
        } else schedule();
        last = null;
    });
    const previousPose = new T.Matrix4(), delta = new T.Matrix4();
    const shift = new T.Vector3(), previousPosition = new T.Vector3();
    function draw(ms) {
        frame = 0;
        if (running && ms-lastPaint<30) { schedule(); return; }
        lastPaint = ms;
        const previousTime = time;
        if (running && last!==null) time += Math.min(.1,(ms-last)/1000);
        last = ms;
        previousPose.copy(model.scene.matrixWorld);
        voyage.update(time,active==='compare',active!=='bottom');
        if (time!==previousTime) {
            if (views[active].whole) {
                shift.setFromMatrixPosition(model.scene.matrixWorld).sub(previousPosition.setFromMatrixPosition(previousPose));
                shift.y *= wideHeaveFollow;
                camera.position.add(shift);
                controls.target.add(shift);
            } else {
                delta.copy(model.scene.matrixWorld).multiply(previousPose.invert());
                camera.position.applyMatrix4(delta);
                controls.target.applyMatrix4(delta);
            }
            controls.update();
        }
        surface.position.x = Math.round(controls.target.x/12)*12;
        surface.position.z = Math.round(controls.target.z/12)*12;
        dome.position.copy(camera.position);
        key.target.position.copy(model.scene.parent.position);
        if (active==='compare') key.target.position.z += laneSpacing/2;
        key.position.copy(key.target.position).add(sunOffset);
        renderer.shadowMap.needsUpdate = true;
        const playing = demo.update(ms/1000);
        renderer.render(scene,camera);
        if (running || playing) schedule();
    }
    function distanceFor(view) {
        const slope = Math.tan(camera.fov*Math.PI/360);
        if (!view.whole) return Math.max(new T.Vector3(...view.offset).length(),view.span/(2*slope*camera.aspect));
        const back = new T.Vector3(...view.offset).normalize();
        const right = new T.Vector3().crossVectors(camera.up,back).normalize();
        const up = new T.Vector3().crossVectors(back,right);
        let distance = 1;
        // Only the bridge and tripod reach 48 m. Keeping the ends at their real height
        // puts the ship closer without losing the bow on a narrow display.
        const envelope = [[0,11,131.5],[0,-8,131.5],[0,12,-131.5],[0,0,-131.5]];
        for (const x of [-20,20]) for (const z of [-73,73]) {
            envelope.push([x,-11,z],[x,16,z]);
        }
        for (const x of [-9,9]) for (const z of [-46,8]) envelope.push([x,44,z]);
        if (view===views.compare) {
            for (const z of [-111,111]) envelope.push([-laneSpacing,2,z]);
            for (const x of [-14,14]) for (const z of [-32,26]) envelope.push([x-laneSpacing,40,z]);
        }
        const target = new T.Vector3(...view.target);
        for (const [x,y,z] of envelope) {
            const p = new T.Vector3(x,y,z).sub(target);
            distance = Math.max(distance,p.dot(back)+1.07*Math.max(
                Math.abs(p.dot(right))/(slope*camera.aspect),Math.abs(p.dot(up))/slope));
        }
        return distance;
    }
    function setView(id) {
        active = id;
        const view = views[id];
        for (const pivot of galleryPivots) pivot.rotation.y = id==='turrets' ? pivot.userData.galleryYaw : 0;
        voyage.update(time,id==='compare',id!=='bottom');
        controls.target.set(...view.target);
        camera.position.set(...view.offset).setLength(distanceFor(view));
        if (view.whole) {
            const ship = model.scene.parent;
            const heading = ship.rotation.y+model.scene.rotation.y;
            controls.target.applyAxisAngle(camera.up,heading).add(ship.position);
            controls.target.y -= (1-wideHeaveFollow)*ship.position.y;
            camera.position.applyAxisAngle(camera.up,heading);
        } else {
            controls.target.applyMatrix4(model.scene.matrixWorld);
            camera.position.applyQuaternion(model.scene.getWorldQuaternion(new T.Quaternion()));
        }
        camera.position.add(controls.target);
        if (id==='compare') loadComparison();
        controls.maxPolarAngle = id === 'bottom' ? Math.PI : Math.PI*.496;
        controls.update();
        for (const button of viewButtons) {
            button.setAttribute('aria-pressed',String(button.dataset.view===id));
        }
        document.querySelector('#note').textContent = id==='compare' && !comparisonReady ? '正在载入榛名号…' : view.note;
        schedule();
    }
    let comparisonReady = false, comparisonPending = false;
    async function loadComparison() {
        if (comparisonReady || comparisonPending) return;
        comparisonPending = true;
        try {
            await voyage.loadEscort();
            comparisonReady = true;
            schedule();
            if (active==='compare') document.querySelector('#note').textContent = views.compare.note;
        } catch(error) {
            console.error(error);
            if (active==='compare') document.querySelector('#note').textContent = '榛名号载入失败。点击“双舰对照”重试。';
        } finally { comparisonPending = false; }
    }
    let previousWidth = 0, previousHeight = 0;
    function resize() {
        const {clientWidth:w,clientHeight:h} = canvas;
        if (!w || !h || (w===previousWidth && h===previousHeight)) return;
        previousWidth = w;
        previousHeight = h;
        renderer.setSize(w,h,false);
        camera.aspect = w/h;
        camera.updateProjectionMatrix();
        setView(active);
    }
    controls.addEventListener('change',schedule);
    document.querySelector('.views').addEventListener('click',event => {
        const button = event.target.closest('button');
        if (button) setView(button.dataset.view || 'full');
    });
    resize();
    new ResizeObserver(resize).observe(canvas);
    schedule();
    status.hidden = true;
}
document.querySelector('a[href="#archive"]').addEventListener('click',() => {
    document.querySelector('#archive').open = true;
});
exhibit().catch(error => {
    status.textContent = '无法载入三维展台。请使用支持 WebGL 2 的浏览器并刷新页面。';
    console.error(error);
});

