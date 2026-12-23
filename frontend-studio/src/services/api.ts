export type Profile={city:string;diet:string;allergens:string[];budget:number;address:string}
export type Dish={rating?:number;spice_level?:number;prep_minutes?:number;next_availability?:string|null;available?:boolean;simulated_hours?:boolean;serving_windows?:string[];meal_periods?:string[];id:string;name:string;price:number;eta:number;quantity?:number;combo_components?:{name:string;quantity:string;allergens:string[];diet:string;jain:boolean}[];allergens:string[];diet:string}
export type Restaurant={id:string;name:string;cuisine:string;rating:number;matches:Dish[]}
export type Cart={items:Dish[];total:number}
export type Order={tracking?:{origin:[number,number];destination:[number,number];restaurant:string;city:string};order_id:string;status:string;cart:Cart}
export async function api<T>(path:string,token:string,body?:unknown,method=body===undefined?'GET':'POST'):Promise<T>{
 const r=await fetch('/api/'+path,{method,headers:{'Content-Type':'application/json',Authorization:'Bearer '+token},body:body===undefined?undefined:JSON.stringify(body)});
 const data=await r.json();if(!r.ok||data.error)throw new Error(typeof(data.error??data.detail)==='string'?(data.error??data.detail):'Request failed');return data as T;
}
export async function chat(token:string,message:string,onEvent:(event:{type:string;data:unknown})=>void){
 const r=await fetch('/api/chat',{method:'POST',headers:{'Content-Type':'application/json',Authorization:'Bearer '+token},body:JSON.stringify({message})});if(!r.ok||!r.body)throw new Error('Chat request failed');const reader=r.body.getReader(),decoder=new TextDecoder();let buf='';while(true){const {done,value}=await reader.read();if(done)break;buf+=decoder.decode(value,{stream:true});const lines=buf.split('\n');buf=lines.pop()??'';for(const line of lines)if(line.trim())onEvent(JSON.parse(line));}buf+=decoder.decode();if(buf.trim())onEvent(JSON.parse(buf));
}
