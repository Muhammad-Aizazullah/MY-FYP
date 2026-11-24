// DEV-ONLY local server: serves the frontend and a minimal in-memory /api so you can sign in and click through.
// It is NOT the real backend. No cameras, alerts or incidents exist unless you add them; nothing is persisted.
const http=require('http'),fs=require('fs'),path=require('path'),crypto=require('crypto');
const users=JSON.parse(fs.readFileSync(path.join(__dirname,'dev-users.json')));
const sessions=new Map();
const db={cameras:[],rules:[],alerts:[],incidents:[],users:users.map(u=>({id:u.id,name:u.name,email:u.email,role:u.role,status:'active'}))};
const mime={'.html':'text/html','.css':'text/css','.js':'text/javascript'};
const send=(r,c,b,h={})=>{r.writeHead(c,{'Content-Type':'application/json',...h});r.end(b===undefined?undefined:JSON.stringify(b))};
http.createServer((q,r)=>{let body='';q.on('data',d=>body+=d);q.on('end',()=>{
 const p=new URL(q.url,'http://x').pathname;
 if(!p.startsWith('/api/')){const f=path.join(__dirname,p=='/'?'index.html':p);
  if(!f.startsWith(__dirname)||['server.js','dev-users.json'].includes(path.basename(f))||!fs.existsSync(f)||fs.statSync(f).isDirectory()){r.writeHead(404);return r.end()}
  r.writeHead(200,{'Content-Type':mime[path.extname(f)]||'application/octet-stream'});return fs.createReadStream(f).pipe(r)}
 let j={};try{j=body?JSON.parse(body):{}}catch{return send(r,400,{})}
 const sid=(q.headers.cookie||'').match(/sid=([a-f0-9]+)/)?.[1],me=sessions.get(sid),[res,id]=p.slice(5).split('/');
 if(res=='auth'&&id=='sign-in'){const u=users.find(x=>x.email==String(j.email).toLowerCase()&&x.password===j.password);if(!u)return send(r,401,{});
  const s=crypto.randomBytes(16).toString('hex');sessions.set(s,u);return send(r,204,undefined,{'Set-Cookie':`sid=${s}; HttpOnly; SameSite=Strict; Path=/`})}
 if(res=='auth'&&id=='sign-out'){sessions.delete(sid);return send(r,204)}
 if(!me)return send(r,401,{});
 if(res=='auth'&&id=='session')return send(r,200,{id:me.id,name:me.name,email:me.email,role:me.role});
 if(res=='me'&&q.method=='PUT'){me.name=j.name;me.email=String(j.email).toLowerCase();return send(r,200,{name:me.name,email:me.email})}
 const admin=me.role=='admin';
 if((['users','cameras','rules'].includes(res)&&(q.method!='GET'||res=='users')&&!admin)||(['incidents','search'].includes(res)&&admin))return send(r,403,{});
 if(res=='search')return send(r,200,{results:[]});
 if(!db[res])return send(r,404,{});
 if(q.method=='GET'){if(!id)return send(r,200,{items:db[res]});const x=db[res].find(v=>v.id==id);return x?send(r,200,x):send(r,404,{})}
 if(q.method=='POST'){if(res=='users'&&db.users.some(u=>u.email==String(j.email).toLowerCase()))return send(r,409,{});
  const n={id:crypto.randomUUID(),...(res=='cameras'?{name:j.name,location:j.location,connection:'offline',analysis:'unavailable'}:res=='rules'?{name:j.name,camera:j.cameraId,condition:j.condition,enabled:true}:res=='users'?{name:j.name,email:String(j.email).toLowerCase(),role:j.role,status:'active'}:{})};
  db[res].push(n);return send(r,201,n)}
 if(q.method=='DELETE'){db[res]=db[res].filter(v=>v.id!=id);return send(r,204)}
 send(r,405,{})})}).listen(8080,()=>console.log('EyeSecure dev server: http://localhost:8080'));