import {MapContainer,TileLayer,CircleMarker,Polyline,Tooltip,useMap} from 'react-leaflet'
import {useEffect} from 'react'
import type {LatLngTuple} from 'leaflet'
import type {Order} from './services/api'
import 'leaflet/dist/leaflet.css'
function Fit({a,b}:{a:LatLngTuple;b:LatLngTuple}){const map=useMap();useEffect(()=>{map.fitBounds([a,b],{padding:[35,35],maxZoom:14})},[map,a[0],a[1],b[0],b[1]]);return null}
export default function DeliveryMap({order}:{order:Order}){
 const g=order.tracking; if(!g)return <p>Map coordinates unavailable for this order.</p>;
 const a:LatLngTuple=g.origin,b:LatLngTuple=g.destination;
 const fraction=order.status==='DELIVERED'?1:order.status==='OUT_FOR_DELIVERY'?0.55:0;
 const courier:LatLngTuple=[a[0]+(b[0]-a[0])*fraction,a[1]+(b[1]-a[1])*fraction];
 return <section className="geo-panel"><div className="geo-caption"><strong>{g.restaurant}</strong><small>SIMULATED · NOT GPS</small></div><MapContainer center={a} zoom={12} scrollWheelZoom={false} className="delivery-map"><TileLayer attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors' url="https://tile.openstreetmap.org/{z}/{x}/{y}.png"/><Fit a={a} b={b}/><Polyline positions={[a,b]} pathOptions={{color:'#17684d',weight:4,dashArray:'8 9'}}/><CircleMarker center={a} radius={8} pathOptions={{color:'#fff',fillColor:'#17684d',fillOpacity:1}}><Tooltip>{g.restaurant}</Tooltip></CircleMarker><CircleMarker center={b} radius={9} pathOptions={{color:'#fff',fillColor:'#b96036',fillOpacity:1}}><Tooltip>{g.city} demonstration destination</Tooltip></CircleMarker>{order.status!=='CANCELLED'&&<CircleMarker center={courier} radius={12} pathOptions={{color:'#17684d',fillColor:'#e6ad59',fillOpacity:1}}><Tooltip>Simulated courier · {order.status.replaceAll('_',' ')}</Tooltip></CircleMarker>}</MapContainer><p>Dashed line is illustrative, not a road route. Destination is the city reference point, not your address. Status updates every 5 seconds.</p></section>
}
