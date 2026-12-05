import * as T from '../runtime/vendor/fleet-three.mjs';
import {bindParts} from './exhibit-parts.mjs';
import {cloneFleetModel,fleetModel} from './fleet-assets.mjs';
import {MODELS} from './fleet-models.mjs';
import {installBowSpray} from './fleet-exhibit/bow_spray.js';
import {attachExhaust} from './fleet-exhibit/exhaust.js';
import stacks from '../runtime/yamato/exhaust.json' with {type:'json'};
import {makeWindFlag,setFlagTime} from './fleet-exhibit/flag_wind.js';
import {cruiseSpeed,cruiseTrack,surfacePose} from './fleet-exhibit/voyage.js';

export const laneSpacing = 80;

export function yamatoVoyage(scene,ocean,model,exhaustTile,schedule) {
    const exhaustLibrary = {ships:stacks,tile:exhaustTile};
    function vessel(id,body,length,lane) {
        const ship = new T.Group();
        ship.name = id;
        ship.rotation.order = 'YXZ';
        ship.add(body);
        scene.add(ship);
        const parts = bindParts(body);
        const spray = installBowSpray(ship,id,cruiseSpeed);
        const waterMeshes = ship.children.filter(child => child !== body);
        let exhaustParent = ship;
        if (body.userData.exhaustOffset) {
            exhaustParent = new T.Group();
            exhaustParent.position.fromArray(body.userData.exhaustOffset);
            ship.add(exhaustParent);
        }
        const exhaust = attachExhaust(exhaustParent,id,exhaustLibrary,schedule);
        return {ship,length,lane,parts,spray,waterMeshes,exhaust};
    }
    // The Yamato GLB faces +Z. The fleet, the water shader and its wake masks face +X.
    model.rotation.y = Math.PI/2;
    const lead = vessel('yamato',model,263,0);
    model.traverse(node => {
        if (!node.userData.windHoist) return;
        node.visible = false;
        lead.ship.add(makeWindFlag({name:node.name,style:node.userData.windStyle??'rays',phase:node.userData.windPhase??.46,
            anchor:node.userData.windHoist,size:node.userData.windSize,edge:[0,0]},node.material.map));
    });

    let escort;
    async function loadEscort() {
        const [base,detail] = await Promise.all([fleetModel('haruna'),fleetModel('detail_haruna')]);
        const body = cloneFleetModel(base);
        body.add(cloneFleetModel(detail));
        escort = vessel('haruna',body,MODELS.haruna[2],laneSpacing);
        escort.ship.visible = false;
    }
    function update(t,compare,seaVisible) {
        const origin = cruiseSpeed*t;
        const track = cruiseTrack(t,-3.1);
        ocean.time.value = t;
        ocean.uniforms.origin.value = origin;
        setFlagTime(t);
        ocean.dome.visible = ocean.surface.visible = seaVisible;
        if (escort) escort.ship.visible = compare;
        const ships = compare && escort ? [lead,escort] : [lead];
        for (const [i,v] of ships.entries()) {
            const a = surfacePose(t,origin,track.side+v.lane,track.yaw,v.length,origin);
            v.ship.position.set(a.x,a.y,a.z);
            v.ship.rotation.set(a.roll,a.yaw,a.pitch);
            v.parts.update(t);
            v.exhaust.update(t,seaVisible ? 2.5 : 0);
            v.ship.updateMatrixWorld(true);
            for (const mesh of v.waterMeshes) mesh.visible = seaVisible;
            if (seaVisible) v.spray(t,origin);
            ocean.hulls.set([a.x,a.z,Math.cos(a.yaw),-Math.sin(a.yaw)],i*4);
            ocean.styles.set([v.length,.85,1,v.ship.userData.bowSprayStrength??0],i*4);
        }
        ocean.styles.fill(0,ships.length*4);
    }
    return {update,loadEscort};
}
