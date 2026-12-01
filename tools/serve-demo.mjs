import http from 'node:http';
import fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath} from 'node:url';

const root=path.resolve(fileURLToPath(new URL('../',import.meta.url)));
const types={'.html':'text/html; charset=utf-8','.css':'text/css; charset=utf-8','.js':'text/javascript; charset=utf-8','.mjs':'text/javascript; charset=utf-8','.json':'application/json; charset=utf-8','.svg':'image/svg+xml','.jpg':'image/jpeg','.png':'image/png','.pdf':'application/pdf','.md':'text/plain; charset=utf-8'};
export function createDemoServer(){return http.createServer(async(req,res)=>{
  try{
    if(!['GET','HEAD'].includes(req.method)){res.writeHead(405,{Allow:'GET, HEAD'}).end();return;}
    const url=new URL(req.url,'http://127.0.0.1');
    if(url.pathname==='/'){res.writeHead(302,{Location:'/examples/cedar-studio/after/overview.html'}).end();return;}
    const relative=decodeURIComponent(url.pathname).replace(/^\/+/,''),target=path.resolve(root,relative);
    const allowed=['examples/cedar-studio','docs'].map(folder=>path.resolve(root,folder));
    const boundary=allowed.find(folder=>target.startsWith(folder+path.sep));
    if(!boundary||!Object.hasOwn(types,path.extname(target))){res.writeHead(404).end();return;}
    const actual=await fs.realpath(target);
    if(!actual.startsWith(boundary+path.sep)){res.writeHead(404).end();return;}
    const bytes=await fs.readFile(actual);
    res.writeHead(200,{'Content-Type':types[path.extname(actual)],'Cache-Control':'no-store','X-Content-Type-Options':'nosniff','Content-Security-Policy':"default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; script-src 'self'; connect-src 'none'; object-src 'none'; base-uri 'none'; form-action 'none'; frame-ancestors 'self'"});res.end(req.method==='HEAD'?undefined:bytes);
  }catch(error){res.writeHead(error.code==='ENOENT'?404:400).end();}
});}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url)){
  const port=Number(process.env.WSS_DEMO_PORT||4369);
  if(!Number.isInteger(port)||port<1024||port>65535)throw Error('Use an unprivileged port between 1024 and 65535.');
  const server=createDemoServer();
  server.listen(port,'127.0.0.1',()=>console.log(`Cedar Studio fictional demo: http://127.0.0.1:${port}/examples/cedar-studio/after/overview.html`));
  const close=()=>server.close(()=>process.exit(0));process.on('SIGINT',close);process.on('SIGTERM',close);
}
