from urllib.parse import urlparse
from mcp.server.transport_security import TransportSecuritySettings
import os, json, sqlite3, secrets, hashlib, time, math, re
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import StreamingResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from typing import Literal
from mcp.server.fastmcp import FastMCP
from mcp.server.auth.provider import AccessToken, TokenVerifier
from mcp.server.auth.settings import AuthSettings
from pydantic import AnyHttpUrl
from mcp.server.auth.middleware.auth_context import get_access_token
from dotenv import load_dotenv
import httpx
load_dotenv()
DB = os.getenv("DB_PATH", "twiggy_official.db")

os.makedirs(
    os.path.dirname(os.path.abspath(DB)),
    exist_ok=True
)
class ManagedConnection(sqlite3.Connection):
    def __exit__(self, exc_type, exc_value, traceback):
        try:
            return super().__exit__(
                exc_type, exc_value, traceback
            )
        finally:
            self.close()


def db():
    c = sqlite3.connect(
        DB,
        timeout=15,
        factory=ManagedConnection
    )
    c.row_factory = sqlite3.Row
    return c

def init():
 with db() as c:
  c.executescript('''CREATE TABLE IF NOT EXISTS users(id TEXT PRIMARY KEY,email TEXT UNIQUE,password TEXT,profile TEXT,token TEXT UNIQUE); CREATE TABLE IF NOT EXISTS cart(uid TEXT,dish TEXT,qty INTEGER,PRIMARY KEY(uid,dish)); CREATE TABLE IF NOT EXISTS confirmations(id TEXT PRIMARY KEY,uid TEXT,snapshot TEXT,expires REAL,used INTEGER DEFAULT 0); CREATE TABLE IF NOT EXISTS orders(id TEXT PRIMARY KEY,uid TEXT,snapshot TEXT,created REAL,cancelled INTEGER DEFAULT 0);''')
 with db() as c:
  c.execute('CREATE TABLE IF NOT EXISTS agent_memory(uid TEXT PRIMARY KEY,payload TEXT,profile TEXT,updated REAL)')
  c.execute('CREATE TABLE IF NOT EXISTS high_ack(uid TEXT PRIMARY KEY,snapshot TEXT,expires REAL)')
init()
from seed import generate, CITIES
R,D=generate(); restaurants={r['id']:r for r in R}; dishes={d['id']:d for d in D}
class Profile(BaseModel):
 diet:Literal['veg','jain','eggetarian','nonveg']='veg'
 allergens:list[str]=[]
 city:str='Chennai'
 budget:float=Field(default=500,gt=0)
 address:str=''
 lat:float|None=None
 lon:float|None=None
class Signup(BaseModel):
 email:str; password:str=Field(min_length=8); profile:Profile
class Login(BaseModel):
 email:str; password:str

def digest(p,s):return hashlib.scrypt(p.encode(),salt=bytes.fromhex(s),n=16384,r=8,p=1).hex()
def create(p,email=None,password=None):
 uid=secrets.token_hex(16); token=secrets.token_urlsafe(32); salt=secrets.token_hex(16)
 with db() as c:c.execute('INSERT INTO users VALUES(?,?,?,?,?)',(uid,email,salt+':'+digest(password,salt) if password else None,p.model_dump_json(),token))
 return {'token':token}
def user(token):
 with db() as c:r=c.execute('SELECT * FROM users WHERE token=?',(token,)).fetchone()
 if not r:raise HTTPException(401,'Invalid token')
 return r['id'],json.loads(r['profile'])
def identity(req):
 scheme,_,token=req.headers.get('authorization','').partition(' ')
 if scheme.lower()!='bearer' or not token.strip():raise HTTPException(401,'Missing bearer credentials')
 return user(token.strip())
from safety import allowed as safe, normalize
from temporal import orderable, describe, availability
from catalogue_categories import is_dessert
def eta(d,p):
 r=restaurants[d['restaurant_id']]; lat=p.get('lat'); lon=p.get('lon'); lat,lon=CITIES.get(p['city'],(r['lat'],r['lon'])) if lat is None or lon is None else (lat,lon); dist=111*math.hypot(lat-r['lat'],(lon-r['lon'])*math.cos(math.radians(lat)));return d['prep_time']+math.ceil(dist*3)+5

def cart(c,uid,p):
 items=[dict(dishes[x['dish']],quantity=x['qty'],eta=eta(dishes[x['dish']],p)) for x in c.execute('SELECT * FROM cart WHERE uid=? ORDER BY dish',(uid,))]; return {'items':items,'total':sum(x['price']*x['quantity'] for x in items)}
def execute(name,args,uid,p):
 with db() as c:
  c.execute('BEGIN IMMEDIATE')
  if name=='search_restaurants':
   result=[]
   for r in R:
    if r['city'].lower()!=p['city'].lower() or not r['open'] or args.get('cuisine') and args['cuisine'].lower() not in r['cuisine'].lower() or r['rating']<(args.get('min_rating') or 0):continue
    matches=[dict(describe(d),eta=eta(d,p)) for d in D if d['restaurant_id']==r['id'] and safe(d,p) and orderable(d) and (not args.get('category') or args['category']=='dessert' and is_dessert(d['name'])) and not ({normalize(a) for a in d['allergens']} & {normalize(a) for a in (args.get('exclude_allergens') or [])}) and (not args.get('dish_query') or args['dish_query'].casefold() in d['name'].casefold()) and d['price']<=min(p['budget'],args.get('max_price') or p['budget']) and eta(d,p)<=(args.get('max_eta') or 999) and (not args.get('spice') or d['spice']=={'spicy':'hot','high':'hot','low':'mild'}.get(args['spice'],args['spice'])) and (not args.get('diet') or args['diet']=='nonveg' or args['diet']=='jain' and d['jain'] or args['diet'] in ('veg','vegetarian') and d['diet']=='veg' or args['diet']=='eggetarian' and d['diet']!='nonveg')]
    if matches:result.append(dict(r,description='Restaurant catalogue',matches=matches[:8]))
   return {'restaurants':result[:20]}
  if name=='get_menu':
   key=args['restaurant_id'].strip().casefold()
   matches=[r for r in R if r['city'].casefold()==p['city'].casefold() and key in (r['id'].casefold(),r['name'].casefold())]
   if len(matches)!=1:return {'error':'Restaurant not found or ambiguous in your city'}
   r=matches[0]
   if not r['open']:return {'error':'Restaurant is closed'}
   return {'restaurant_id':r['id'],'items':[dict(describe(d),eta=eta(d,p)) for d in D if d['restaurant_id']==r['id'] and safe(d,p)]}
  if name=='view_cart':return cart(c,uid,p)
  if name=='add_to_cart' and args.get('batch') is not None:
   from group_cart import validate_batch
   current=c.execute('SELECT profile FROM users WHERE id=?',(uid,)).fetchone()
   if not current or json.loads(current[0])!=p:return {'error':'Profile changed; request a fresh plan'}
   if cart(c,uid,p)['items']:return {'error':'Group selection requires an empty cart; existing cart unchanged'}
   items,error=validate_batch(args['batch'],p,dishes,restaurants,lambda d,p: safe(d,p) and orderable(d))
   if error:return {'error':error}
   c.executemany('INSERT INTO cart VALUES(?,?,?)',[(uid,i,q) for i,q in items])
   c.execute('DELETE FROM high_ack WHERE uid=?',(uid,));c.execute('DELETE FROM confirmations WHERE uid=?',(uid,));return cart(c,uid,p)
  if name=='add_to_cart':
   d=dishes.get(args['dish_id'].strip().upper()); q=args.get('quantity',1)
   if not d or not isinstance(q,int) or q<0 or q>99:return {'error':'Invalid dish or quantity'}
   r=restaurants[d['restaurant_id']]
   if q and (not safe(d,p) or not r['open'] or r['city'].lower()!=p['city'].lower()):return {'error':'Diet, allergen, location or availability restriction'}
   if q and not orderable(d):return {'error':'Outside simulated serving hours: '+', '.join(availability(d)['serving_windows'])}
   old=cart(c,uid,p); prior=next((x['quantity'] for x in old['items'] if x['id']==d['id']),0)
   if q and any(x['restaurant_id']!=d['restaurant_id'] for x in old['items']):return {'error':'Cart must contain dishes from one restaurant'}
   if q and old['total']+(q-prior)*d['price']>p['budget']:return {'error':'Budget exceeded'}
   if q:c.execute('INSERT OR REPLACE INTO cart VALUES(?,?,?)',(uid,d['id'],q))
   else:c.execute('DELETE FROM cart WHERE uid=? AND dish=?',(uid,d['id']))
   c.execute('DELETE FROM high_ack WHERE uid=?',(uid,));c.execute('DELETE FROM confirmations WHERE uid=?',(uid,));return cart(c,uid,p)
  if name in ('preview_order','place_order'):
   s=cart(c,uid,p)
   if not s['items'] or s['total']>p['budget'] or any(not safe(x,p) or not restaurants[x['restaurant_id']]['open'] for x in s['items']):return {'error':'Cart fails checkout validation'}
   if any(not orderable(x) for x in s['items']):return {'error':'A cart item is outside simulated serving hours. Review the menu.'}
   snap=json.dumps(s,sort_keys=True)
   if name=='preview_order':
    if s['total']>2000:
      ack=c.execute('SELECT snapshot,expires FROM high_ack WHERE uid=?',(uid,)).fetchone()
      if not args.get('high_value_ack') or not ack or ack[0]!=snap or ack[1]<time.time():
       c.execute('INSERT OR REPLACE INTO high_ack VALUES(?,?,?)',(uid,snap,time.time()+300))
       return {'error':'Explicit additional high-value confirmation required'}
      c.execute('DELETE FROM high_ack WHERE uid=?',(uid,))
    cid=secrets.token_urlsafe(32);c.execute('INSERT INTO confirmations VALUES(?,?,?,?,0)',(cid,uid,snap,time.time()+300));return dict(s,confirmation_id=cid,expires_in=300)
   row=c.execute('SELECT * FROM confirmations WHERE id=? AND uid=?',(args['confirmation_id'],uid)).fetchone()
   if not row or row['used'] or row['expires']<time.time() or row['snapshot']!=snap:return {'error':'Invalid or expired confirmation'}
   oid=secrets.token_hex(12);c.execute('UPDATE confirmations SET used=1 WHERE id=?',(row['id'],));c.execute('INSERT INTO orders VALUES(?,?,?,?,0)',(oid,uid,snap,time.time()));c.execute('DELETE FROM cart WHERE uid=?',(uid,));return {'order_id':oid,'status':'PLACED'}
  if name in ('track_order','cancel_order'):
   o=c.execute('SELECT * FROM orders WHERE id=? AND uid=?',(args['order_id'],uid)).fetchone()
   if not o:return {'error':'Order not found'}
   status='CANCELLED' if o['cancelled'] else ['PLACED','ACCEPTED','PREPARING','OUT_FOR_DELIVERY','DELIVERED'][min(4,int((time.time()-o['created'])/20))]
   if name=='cancel_order':
    if status not in ('PLACED','ACCEPTED'):return {'error':'Cannot cancel at this stage'}
    c.execute('UPDATE orders SET cancelled=1 WHERE id=?',(o['id'],));status='CANCELLED'
   return {'order_id':o['id'],'status':status,'cart':json.loads(o['snapshot'])}
  return {'error':'Unknown tool'}
class Verify(TokenVerifier):
 async def verify_token(self,token):
  try:uid,_=user(token);return AccessToken(token=token,client_id=uid,scopes=[])
  except HTTPException:return None
# Allow only loopback and the explicitly configured public service host.
PUBLIC_URL = os.getenv("PUBLIC_URL", "http://localhost:8000").rstrip("/")
PUBLIC_HOST = urlparse(PUBLIC_URL).netloc
if not PUBLIC_HOST or urlparse(PUBLIC_URL).scheme not in ("http", "https"):
 raise ValueError("PUBLIC_URL must be an absolute HTTP(S) URL")

transport_security = TransportSecuritySettings(
 enable_dns_rebinding_protection=True,
 allowed_hosts=list(dict.fromkeys([
  "localhost", "localhost:*", "127.0.0.1", "127.0.0.1:*",
  "[::1]", "[::1]:*", PUBLIC_HOST,
 ])),
 allowed_origins=list(dict.fromkeys([
  "http://localhost:8000", "http://localhost:5173",
  "http://127.0.0.1:8000", "http://127.0.0.1:5173",
  PUBLIC_URL,
 ])),
)
mcp = FastMCP(
 "Twiggy Genie",
 stateless_http=True,
 json_response=True,
 streamable_http_path="/mcp",
 token_verifier=Verify(),
 auth=AuthSettings(
  issuer_url=AnyHttpUrl(PUBLIC_URL),
  resource_server_url=AnyHttpUrl(PUBLIC_URL + "/mcp"),
 ),
 transport_security=transport_security,
)
def run(name,args):
 access = get_access_token()
 if access is not None:
  token = access.token
 else:
  # Recover credentials only from the current MCP HTTP request.
  request = mcp.get_context().request_context.request
  authorization = request.headers.get('authorization', '') if request is not None else ''
  scheme, _, token = authorization.partition(' ')
  if scheme.lower() != 'bearer' or not token.strip():
   raise HTTPException(401, 'Missing MCP bearer credentials')
  token = token.strip()
 return execute(name,args,*user(token))
@mcp.tool()
def search_restaurants(cuisine:str|None=None,max_price:float|None=None,min_rating:float|None=None,max_eta:int|None=None,spice:str|None=None,diet:str|None=None,exclude_allergens:list[str]|None=None,dish_query:str|None=None,category:Literal['dessert']|None=None)->dict:return run('search_restaurants',locals())
@mcp.tool()
def get_menu(restaurant_id:str)->dict:return run('get_menu',locals())
@mcp.tool()
def add_to_cart(dish_id:str="",quantity:int=1,batch:list[dict]|None=None)->dict:
 """Set absolute quantity; zero removes the item."""
 return run('add_to_cart',locals())
@mcp.tool()
def view_cart()->dict:return run('view_cart',{})
@mcp.tool()
def preview_order(high_value_ack:bool=False)->dict:return run('preview_order',locals())
@mcp.tool()
def place_order(confirmation_id:str)->dict:return run('place_order',locals())
@mcp.tool()
def track_order(order_id:str)->dict:return run('track_order',locals())
@mcp.tool()
def cancel_order(order_id:str)->dict:return run('cancel_order',locals())
def ensure_evaluator_account():
    email = os.getenv("DEMO_EMAIL", "").strip().lower()
    password = os.getenv("DEMO_PASSWORD", "")

    if not email and not password:
        return

    if not email or len(password) < 8:
        raise RuntimeError("Invalid evaluator account configuration")

    with db() as c:
        existing = c.execute(
            "SELECT id FROM users WHERE email=?",
            (email,)
        ).fetchone()

    if existing:
        return

    demo_profile = Profile(
        diet="veg",
        allergens=["peanut"],
        city="Chennai",
        budget=500,
        address="Anna Nagar, Chennai"
    )

    try:
        create(demo_profile, email, password)
        print("Evaluator account initialized successfully")
    except sqlite3.IntegrityError:
        with db() as c:
            existing = c.execute(
                "SELECT id FROM users WHERE email=?",
                (email,)
            ).fetchone()
        if not existing:
            raise


@asynccontextmanager
async def lifespan(app):
 ensure_evaluator_account()
 async with mcp.session_manager.run():yield
app=FastAPI(lifespan=lifespan)
@app.get("/health")
def health_check():
    try:
        with db() as c:
            c.execute("SELECT 1").fetchone()

        return {
            "status": "healthy",
            "service": "Twiggy Genie",
            "version": "10.1.0",
            "database": "connected",
            "restaurants": len(restaurants),
            "dishes": len(dishes)
        }

    except sqlite3.Error:
        raise HTTPException(
            status_code=503,
            detail="Database unavailable"
        )
@app.post('/api/eval/token')
def eval_token(p:Profile):return create(p)
@app.post('/api/signup')
def signup(s:Signup):
 try:return create(s.profile,s.email.lower(),s.password)
 except sqlite3.IntegrityError:raise HTTPException(409,'Email already exists')
@app.post('/api/login')
def login(s:Login):
 with db() as c:r=c.execute('SELECT * FROM users WHERE email=?',(s.email.lower(),)).fetchone()
 if not r:raise HTTPException(401,'Invalid credentials')
 salt,h=r['password'].split(':')
 if not secrets.compare_digest(h,digest(s.password,salt)):raise HTTPException(401,'Invalid credentials')
 return {'token':r['token']}
@app.get('/api/profile')
def profile(req:Request):return identity(req)[1]
@app.put('/api/profile')
def update(p:Profile,req:Request):
 uid,_=identity(req)
 with db() as c:c.execute('DELETE FROM agent_memory WHERE uid=?',(uid,));c.execute('DELETE FROM high_ack WHERE uid=?',(uid,));c.execute('UPDATE users SET profile=? WHERE id=?',(p.model_dump_json(),uid));c.execute('DELETE FROM confirmations WHERE uid=?',(uid,));c.execute('DELETE FROM cart WHERE uid=?',(uid,))
 return p
@app.post('/api/tools/{name}')
def tool(name:str,args:dict,req:Request):return execute(name,args,*identity(req))
@app.post('/api/catalogue')
def catalogue(args:dict,req:Request):
 _,p=identity(req)
 query=str(args.get('dish_query','')).strip().casefold()[:120]
 result=[]
 for r in R:
  if r['city'].casefold()!=p['city'].casefold():continue
  matches=[]
  for d in D:
   if d['restaurant_id']!=r['id'] or not safe(d,p):continue
   if query and not any(query in str(v).casefold() for v in (d['name'],r['name'],r['cuisine'])):continue
   if d['price']>min(p['budget'],args.get('max_price') or p['budget']):continue
   if eta(d,p)>(args.get('max_eta') or 999):continue
   if args.get('diet')=='veg' and d['diet']!='veg':continue
   matches.append(dict(describe(d),eta=eta(d,p)))
  if matches or not query and not args:
   result.append(dict(id=r['id'],name=r['name'],cuisine=r['cuisine'],rating=r['rating'],open=r['open'],matches=matches))
 return {'restaurants':result}
class TwinRequest(BaseModel):
 budget:float=Field(gt=0,le=1000000,allow_inf_nan=False)
 minutes:int=Field(ge=1,le=1440)
 query:str=Field(default='',max_length=120)
@app.post('/api/decision-twin')
def decision_twin(args:TwinRequest,req:Request):
 from decision_twin import simulate
 uid,p=identity(req)
 with db() as c: current=cart(c,uid,p)
 return simulate(p,restaurants,D,eta,args.budget,args.minutes,args.query.strip(),current['total'])
class GroupPerson(BaseModel):
 name:str=Field(min_length=1,max_length=80)
 diet:Literal['veg','jain','eggetarian','nonveg']='veg'
 allergens:list[str]=Field(default_factory=list,max_length=30)
 budget:float=Field(gt=0,le=1000000,allow_inf_nan=False)
 preference:str=Field(default='',max_length=120)
class GroupRequest(BaseModel):
 people:list[GroupPerson]=Field(min_length=1,max_length=30)
 budget:float=Field(gt=0,le=1000000,allow_inf_nan=False)
 minutes:int=Field(ge=1,le=1440)
@app.post('/api/group-twin')
def group_twin(args:GroupRequest,req:Request):
 from person_optimizer import allocate, diagnose
 uid,p=identity(req)
 with db() as c: current=cart(c,uid,p)
 if current['items']:return {'plans':[],'error':'Group planning requires an empty cart'}
 budget=min(args.budget,p['budget'])
 result={'restaurants':[dict(r,matches=[dict(describe(d),eta=eta(d,p)) for d in D if d['restaurant_id']==r['id']]) for r in R if r['city'].casefold()==p['city'].casefold()]}
 return {'plans':allocate(result,p,[x.model_dump() for x in args.people],budget,args.minutes),'diagnostics':diagnose(result,p,[x.model_dump() for x in args.people],budget,args.minutes),'budget':budget,'read_only':True,'notice':'One catalogue serving per person. Listed allergens only. No order or cart change. ETA and serving hours may be simulated.'}
class GroupSelection(GroupRequest):
 dish_ids:list[str]=Field(min_length=1,max_length=30)
@app.post('/api/group-select')
def group_select(args:GroupSelection,req:Request):
 from group_selection import validate_selection
 uid,p=identity(req)
 with db() as c:
  c.execute('BEGIN IMMEDIATE')
  current=c.execute('SELECT profile FROM users WHERE id=?',(uid,)).fetchone()
  if not current or json.loads(current[0])!=p:raise HTTPException(409,'Profile changed; regenerate plan')
  if cart(c,uid,p)['items']:raise HTTPException(409,'Existing cart unchanged; empty it first')
  try:items=validate_selection(args.dish_ids,[x.model_dump() for x in args.people],p,args.budget,args.minutes,dishes,restaurants,eta,orderable)
  except ValueError as e:raise HTTPException(400,str(e))
  c.executemany('INSERT INTO cart VALUES(?,?,?)',[(uid,i,q) for i,q in items])
  c.execute('DELETE FROM high_ack WHERE uid=?',(uid,));c.execute('DELETE FROM confirmations WHERE uid=?',(uid,))
  return cart(c,uid,p)
@app.get('/api/orders')
def orders(req:Request):
 uid,p=identity(req)
 with db() as c:ids=[r[0] for r in c.execute('SELECT id FROM orders WHERE uid=? ORDER BY created DESC',(uid,))]
 result=[]
 for i in ids:
  order=execute('track_order',{'order_id':i},uid,p)
  items=order.get('cart',{}).get('items',[])
  if items:
   r=restaurants.get(items[0].get('restaurant_id'))
   if r and r['city'] in CITIES:
    order['tracking']={'origin':[r['lat'],r['lon']],'destination':list(CITIES[r['city']]),'restaurant':r['name'],'city':r['city']}
  result.append(order)
 return result
# Keep the MCP ASGI application intact, including its authentication stack.
mcp_app = mcp.streamable_http_app()
class MCPDispatch:
 def __init__(self, app):
  self.app = app
 async def __call__(self, scope, receive, send):
  if scope['type'] == 'http' and (scope['path'].rstrip('/') == '/mcp' or scope['path'].startswith('/.well-known/')):
   if scope['path'] == '/mcp/':
    scope = dict(scope, path='/mcp', raw_path=b'/mcp')
   await mcp_app(scope, receive, send)
  else:
   await self.app(scope, receive, send)
app.add_middleware(MCPDispatch)
from agent import router
app.include_router(router)
@app.middleware("http")
async def html_cache_policy(request: Request, call_next):
    response = await call_next(request)

    content_type = response.headers.get("content-type", "").lower()

    if content_type.startswith("text/html"):
        response.headers["Cache-Control"] = "no-cache, must-revalidate"
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"

    return response
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

frontend_candidates = [
    BASE_DIR / "frontend_dist",
    BASE_DIR / "frontend-studio" / "dist",
    BASE_DIR / "frontend-v6" / "dist",
    BASE_DIR / "frontend",
]

frontend_directory = next(
    (path for path in frontend_candidates if path.is_dir()),
    None
)

if frontend_directory is not None:
    app.mount(
        "/",
        StaticFiles(
            directory=str(frontend_directory),
            html=True
        ),
        name="frontend"
    )
