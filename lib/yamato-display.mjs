import * as T from '../runtime/vendor/fleet-three.mjs';
import {onModelTap, pickModel} from './fleet-exhibit/model_pick.js';
import {gunSmokeTexture, muzzlePuff, recoilAmount, GUN_SMOKE_PUFFS, GUN_SMOKE_END} from './fleet-gun-cues.mjs';
import {fleetSound} from './fleet-exhibit/sea_sound.js';

export function exhibitAudio() {
    const sea = document.querySelector('#ambience');
    const music = document.querySelector('#music');
    const start = document.querySelector('#enable-audio');
    const bed = fleetSound({
        sea:document.querySelector('#sea-loop').getAttribute('src'),
        music:document.querySelector('#score-loop').getAttribute('src'),
        seconds:54,
    },sea,music);
    const tick = () => bed.tick(performance.now()/1000,!document.hidden,'yamato');
    function unlock() {
        tick();
        bed.unlock();
        start.hidden = true;
        sea.hidden = music.hidden = false;
    }
    start.addEventListener('click',unlock);
    for (const button of [sea,music]) button.addEventListener('click',tick,true);
    document.addEventListener('visibilitychange',tick);
    window.addEventListener('pageshow',tick);
    if (music.disabled && sea.disabled) start.disabled = true;
    return {unlock,report:bed.gunReport};
}

export function gunDisplay({scene,model,camera,canvas,audio,schedule}) {
    const guns = [];
    const slides = new Map(), moving = new Set();
    model.traverse(node => {
        if (!node.userData.exhibitGun) return;
        guns.push(node);
        const barrels = node.children.find(child => child.userData.displayRecoil > 0);
        if (barrels) {
            const offset = new T.Vector3(...node.userData.effectAxis).normalize()
                .multiplyScalar(-barrels.userData.displayRecoil);
            slides.set(node,{barrels,home:barrels.position.clone(),offset,amount:0,start:0});
        }
    });
    const byLabel = new Map(guns.map(gun => [gun.userData.exhibitGun,gun]));
    const map = gunSmokeTexture();
    const flashes = [], clouds = [], events = [];
    const sizes = {heavy:4.1,medium:1.85,light:.72};
    const cue = document.querySelector('#demo-cue');
    let flashCount = 0, cloudCount = 0;
    function stamp(point,size,color,alpha,roll,glow) {
        const pool = glow ? flashes : clouds;
        const index = glow ? flashCount++ : cloudCount++;
        let sprite = pool[index];
        if (!sprite) {
            sprite = new T.Sprite(new T.SpriteMaterial({map,depthWrite:false}));
            if (glow) sprite.material.blending = T.AdditiveBlending;
            scene.add(sprite);
            pool.push(sprite);
        }
        sprite.visible = true;
        sprite.position.copy(point);
        sprite.scale.setScalar(size);
        sprite.material.color.setHex(color);
        sprite.material.opacity = alpha;
        sprite.material.rotation = roll;
    }

    function play(node) {
        if (!node) return;
        const now = performance.now()/1000;
        if (events.some(e => e.node===node && now-e.start<.42)) return;
        const {gunClass, effectPorts, effectAxis, exhibitGun} = node.userData;
        const size = sizes[gunClass];
        const ports = [];
        for (let i=0;i<effectPorts.length;i+=3) {
            ports.push(node.localToWorld(new T.Vector3().fromArray(effectPorts,i)));
        }
        const axis = new T.Vector3(...effectAxis).transformDirection(node.matrixWorld);
        if (events.length===4) events.shift();
        const point = ports[0];
        audio.unlock();
        audio.report(size,camera.position.distanceTo(point),T.MathUtils.clamp(point.clone().project(camera).x,-1,1));
        const start = performance.now()/1000;
        const slide = slides.get(node);
        if (slide) {
            slide.start = start;
            moving.add(slide);
        }
        events.push({node,ports,axis,size,start,slide});
        cue.textContent = exhibitGun+' · 开火演示';
        cue.hidden = false;
        schedule();
    }

    onModelTap(canvas,event => {
        const hit = pickModel(event,canvas,camera,model);
        let node = hit?.object;
        while (node && !node.userData.exhibitGun) {
            if (node.userData.fixedGun) {
                node = byLabel.get(node.userData.fixedGun);
                break;
            }
            node = node.parent;
        }
        if (node) return {label:node.userData.exhibitGun+' · 点击开火',activate:() => play(node)};
    });
    const point = new T.Vector3(), tip = new T.Vector3(), direction = new T.Vector3();
    function update(now) {
        flashCount = cloudCount = 0;
        // A slide finishes its return even if a later burst reuses its smoke slot.
        for (const slide of moving) {
            const age = Math.max(0,now-slide.start);
            slide.amount = age < .06 ? Math.sin(Math.PI*.5*age/.06) : recoilAmount((age-.06)*.72);
            slide.barrels.position.copy(slide.home).addScaledVector(slide.offset,slide.amount);
            if (age >= .06 && slide.amount === 0) moving.delete(slide);
        }
        while (events.length && now-events[0].start>GUN_SMOKE_END) events.shift();
        for (const e of events) {
            const age = Math.max(0,now-e.start);
            for (const [i,origin] of e.ports.entries()) {
                if (age<.16) {
                    const pulse = 1-age/.16;
                    tip.fromArray(e.node.userData.effectPorts,3*i);
                    if (e.slide) tip.addScaledVector(e.slide.offset,e.slide.amount);
                    e.node.localToWorld(tip);
                    direction.fromArray(e.node.userData.effectAxis).transformDirection(e.node.matrixWorld);
                    point.copy(tip).addScaledVector(direction,e.size*(.3+age*7));
                    stamp(point,e.size*(1.8+age*6),0xff9b45,pulse,i,true);
                    stamp(point,e.size*1.05,0xffefd2,pulse,i,true);
                }
                for (let k=0;k<GUN_SMOKE_PUFFS;k++) {
                    const puff = muzzlePuff(age,k,e.size,i*1.71);
                    if (!puff) continue;
                    point.copy(origin).addScaledVector(e.axis,puff.reach);
                    point.x += puff.x;
                    point.y += puff.y;
                    point.z += puff.z;
                    stamp(point,puff.diameter,0xaab1b0,puff.opacity,puff.rotation,false);
                }
            }
        }
        for (let i=flashCount;i<flashes.length;i++) flashes[i].visible = false;
        for (let i=cloudCount;i<clouds.length;i++) clouds[i].visible = false;
        cue.hidden = events.length===0;
        return events.length>0 || moving.size>0;
    }
    const primary = guns.find(node => node.userData.exhibitGun==='一号主炮塔');
    return {update,main:() => play(primary)};
}

