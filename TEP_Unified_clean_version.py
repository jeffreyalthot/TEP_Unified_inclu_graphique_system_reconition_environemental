#!/usr/bin/env python3
"""TEP Unified V81 | Principe TEP et TEP Core — Jeffrey Althot
Python 3.11+. Exécuter avec --help, --guide ou importer TEP_Unified.
Les commandes historiques utilisent le dossier voisin TEP_Adaptive.
"""
import argparse, ast, base64, hashlib, io, json, math, os, re, shutil
import sqlite3, subprocess, sys, tempfile, zipfile
from pathlib import Path


CREDIT = "Principe TEP et TEP Core — Jeffrey Althot"
VERSION = 81
SHA = "700352627dcf3ae8979893d0109a7438aaf7d6a0f859181847beb6dcca3968d4"
LEGACY = ('discover', 'certificate', 'primitive', 'obstacle3d', 'compare-fields', 'compare-surfaces', 'graphite', 'status', 'verify', 'rational', 'coupled-certificate', 'fluid', 'mechanics', 'compare-periodic', 'nonhydro-certificate', 'implicit', 'thermal-fluid', 'pipe-validation', 'mechanics-affine', 'thermal-actuation', 'mixed-certificate', 'implicit-noisy', 'implicit-noisy-dense', 'fsi-thermal', 'compare-spacetime', 'heterogeneous-certificate', 'implicit-noisy-bic', 'fsi-deformable', 'qualify-fields', 'fsi-continuum-at2', 'mesh-dual-certificate', 'implicit-independent', 'qualify-fracture', 'sharp-piston', 'sharp-thermoelastic', 'thermoelastic', 'continuous-mechanical-certificate', 'thermo-experiment', 'sharp-at2', 'tensile-continuous-certificate', 'qualify-moving-fields', 'leakage-experiment', 'full-fsi-at2', 'crack-contact', 'crack-cycle', 'at2-convergence', 'dcb-experiment', 'convert-at2', 'friction-contact', 'crack-flow', 'coupled-crack-flow', 'extracted-crack-flow', 'wetting-front', 'at2-resume', 'energy-conversion', 'energy-demo', 'energy-propagation', 'dynamic-cohesive', 'surface-contact', 'moving-crack-mass', 'hydro-contact', 'sliding-contact', 'branching-crack', 'acceptance-v78')

# TEP Core 1.0.0 original, également présent dans l'archive.

import hmac, secrets, time

def double_sha256(x):
    return hashlib.sha256(hashlib.sha256(str(x).encode('ascii')).digest()).digest()

def secondaire(h2, candidat, n):
    if candidat is not None and 0 <= candidat < n and hmac.compare_digest(double_sha256(candidat), h2):
        return candidat
    return None

def candidats(n, limite=100000, mode='hasard', delai=.01):
    if mode not in ('hasard','silence') or n < 1 or limite < 1 or delai < 0:
        raise ValueError('Parametres invalides')
    for k in range(1, limite+1):
        if mode == 'silence':
            time.sleep(delai); candidat=None
        else: candidat=secrets.randbelow(n)
        yield k, candidat

def mecanisme(h2, n, limite=100000, mode='hasard', delai=.01):
    for k, candidat in candidats(n, limite, mode, delai):
        signal=secondaire(h2,candidat,n)
        if signal is not None:
            yield signal

def resoudre(condition, n, limite=100000, mode='hasard', delai=.01):
    """Adaptateur expérimental: remplace uniquement le critère de validation par un prédicat mathématique. None signifie aucune solution trouvée."""
    for k, candidat in candidats(n, limite, mode, delai):
        if candidat is not None and 0 <= candidat < n and condition(candidat):
            return candidat
    return None

__version__ = '1.0.0'

def experience(secret, n, limite=100000, mode='hasard', delai=.01):
    """Reproduit la boucle originale pour une valeur synthétique connue."""
    if not 0 <= secret < n:
        raise ValueError('Secret hors champ')
    h2 = double_sha256(secret)
    debut = time.monotonic()
    exact = False
    autres = 0
    for k, candidat in candidats(n, limite, mode, delai):
        signal = secondaire(h2, candidat, n)
        if signal is not None:
            if signal == secret:
                exact = True
                break
            autres += 1
    return dict(tentatives=k, reponse=signal if exact else None,
                attendue=secret, exact=exact, autres_preimages=autres,
                secondes=time.monotonic()-debut)

CORE_VERSION = __version__
__version__ = "81.0.0"

def encode(x):
    return json.dumps(x, ensure_ascii=False, allow_nan=False, sort_keys=True)

ROOT = Path(__file__).resolve().parent
MANIFEST_SHA = "e7157497bc580e8f59df8f932f1a056fdb107352552e642b4d7ab2e9dc5db8d5"

def historical_files():
    """Lire uniquement les fichiers référencés, sans importer le code historique."""
    index = ROOT / "V78.sha256"
    if not index.is_file() or not (ROOT / "TEP_Adaptive").is_dir():
        raise FileNotFoundError("Pour la V78, garder TEP_Adaptive et V78.sha256 à côté de TEP_Unified.py")
    data = index.read_bytes()
    if hashlib.sha256(data).hexdigest() != MANIFEST_SHA:
        raise ValueError("Inventaire V78 altéré")
    for line in data.decode("utf8").splitlines():
        digest, name = line.split("  ", 1)
        content = (ROOT / name).read_bytes()
        if hashlib.sha256(content).hexdigest() != digest:
            raise ValueError("Fichier V78 altéré : " + name)
        yield name, content

def archive():
    """Compatibilité Python. Construire un ZIP en mémoire uniquement sur demande."""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for name, content in historical_files():
            z.writestr(name, content)
    return zipfile.ZipFile(buf)

def extract(folder):
    dest = Path(folder)
    dest.mkdir(parents=True, exist_ok=False)
    try:
        for name, content in historical_files():
            path = dest / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
    except Exception:
        shutil.rmtree(dest, ignore_errors=True)
        raise
    return dest / "TEP_Adaptive"

def legacy(name, data=None, timeout=1800):
    """Usage local de confiance uniquement. Les fichiers temporaires sont supprimés."""
    if name not in LEGACY:
        raise ValueError("Commande V78 inconnue")
    with tempfile.TemporaryDirectory() as temp:
        root = extract(Path(temp)/"run")
        bridge = """
import json, numpy as np, engine_v78
original = json.JSONEncoder.default
def convert(self,obj):
    if isinstance(obj,np.generic): return obj.item()
    if isinstance(obj,np.ndarray): return obj.tolist()
    return original(self,obj)
json.JSONEncoder.default=convert
raise SystemExit(engine_v78.main())
"""
        args = [sys.executable, "-B", "-c", bridge, name]
        if data is not None:
            p = Path(temp)/"input.json"
            p.write_text(encode(data),encoding="utf8")
            args.append(str(p))
        env = dict(os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", PYTHONUTF8="1")
        proc = subprocess.run(args,cwd=root,env=env,capture_output=True,
                              encoding="utf8",timeout=timeout)
        if proc.returncode and not proc.stdout:
            raise RuntimeError(proc.stderr[-2000:])
        result = json.loads(proc.stdout)
        if proc.returncode:
            raise RuntimeError(encode(result)[:2000])
        return result

def normalize(text):
    if not isinstance(text,str) or not 0 < len(text) <= 768:
        raise ValueError("Texte de 1 à 768 caractères")
    text = text.strip().translate(str.maketrans({"−":"-","×":"*","÷":"/","²":"^2","³":"^3","·":"*"}))
    text = re.sub(r'(?<=\d),(?=\d)', '.', text)
    text = re.sub(r'(?<=\d)(?=[a-zA-Z(])|(?<=\))(?=[a-zA-Z0-9(])','*',text)
    return text.replace("^","**")

def algebra(text, values=None, operation="auto", variable="x", domain="real", _steps=None):
    """Polynômes rationnels bornés et fonctions numériques. Aucune évaluation Python."""
    import sympy as s
    text = normalize(text)
    if not re.fullmatch(r'[A-Za-z0-9. +*/()=;\-\t\n]+', text):
        raise ValueError("Notation non reconnue")
    if operation=="_predicate" and variable!="x": raise ValueError("x requis")
    if domain not in ("real","complex"):
        raise ValueError("Domaine invalide")
    values = {} if values is None else values
    def valid(v):
        return isinstance(v,str) and re.fullmatch("[a-zA-Z][a-zA-Z0-9]{0,11}",v)
    if not isinstance(values,dict) or len(values)>12 or not valid(variable):
        raise ValueError("Variables invalides")
    variables = {}
    for key,val in values.items():
        if not valid(key) or type(val) not in (float,int) or not math.isfinite(val) or abs(val)>1e50:
            raise ValueError("Valeur invalide")
        variables[key] = s.Rational(str(val))
    names = set()
    funcs = {"sqrt":s.sqrt,"sin":s.sin,"cos":s.cos,"tan":s.tan,"log":s.log,"exp":s.exp,"abs":s.Abs}
    def parse(expr):
        expr = expr.strip()
        tree = ast.parse(expr,mode="eval")
        if sum(1 for _ in ast.walk(tree))>100:
            raise ValueError("Expression trop longue")
        def visit(n):
            val,degree=evaluate(n)
            if _steps is not None:
                _steps.append(dict(action=type(n).__name__,expression=ast.get_source_segment(expr,n),
                                   value=str(val),degree_bound=degree))
            return val,degree
        def evaluate(n):
            if isinstance(n,ast.Constant) and type(n.value) in (float,int):
                token = ast.get_source_segment(expr,n)
                if len(token)<=32 and re.fullmatch(r'[0-9]*\.?[0-9]+',token):
                    return s.Rational(token),0
            if isinstance(n,ast.Name) and valid(n.id) and n.id not in ("True","False","None"):
                if n.id in variables:
                    return variables[n.id],0
                if n.id=="pi":
                    return s.pi,0
                names.add(n.id)
                if len(names)>8:
                    raise ValueError("Maximum 8 inconnues")
                return s.Symbol(n.id),1
            if isinstance(n,ast.UnaryOp) and isinstance(n.op,(ast.USub,ast.UAdd)):
                x,d = visit(n.operand)
                return (-x if isinstance(n.op,ast.USub) else x),d
            if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id in funcs and len(n.args)==1 and not n.keywords:
                x,d = visit(n.args[0])
                if d or x.is_real is not True or abs(float(x))>10000 or x.has(*[s.sin,s.cos,s.exp,s.log,s.tan]):
                    raise ValueError("Fonction numérique simple attendue")
                return funcs[n.func.id](x),0
            if isinstance(n,ast.BinOp):
                a,i = visit(n.left)
                b,j = visit(n.right)
                if isinstance(n.op,ast.Add): return a+b,max(i,j)
                if isinstance(n.op,ast.Sub): return a-b,max(i,j)
                if isinstance(n.op,ast.Mult) and i+j<=12: return a*b,i+j
                if isinstance(n.op,ast.Div) and not j and b.is_zero is False: return a/b,i
                if isinstance(n.op,ast.Pow) and b.is_Integer and -12<=b<=12 and i*abs(b)<=12:
                    if b<0 and (i or a.is_zero is not False):
                        raise ValueError("Puissance négative interdite ici")
                    if a.is_Rational and max(int(a.p).bit_length(),int(a.q).bit_length())*abs(int(b))>2048:
                        raise ValueError("Puissance trop grande")
                    return a**b,int(i*b)
            raise ValueError("Opération non prise en charge ou division invalide")
        val,degree = visit(tree.body)
        if val.has(s.zoo,s.nan,s.oo,-s.oo) or (domain=="real" and val.is_real is False):
            raise ValueError("Résultat hors domaine")
        return val
    rows = text.split(";")
    if len(rows)>8: raise ValueError("Maximum 8 équations")
    eqs = []
    for row in rows:
        parts = row.split("=")
        if len(parts)>2: raise ValueError("Un seul = par équation")
        eqs.append(parse(parts[0])-(parse(parts[1]) if len(parts)==2 else 0))
        if _steps is not None and len(parts)==2:
            _steps.append(dict(action="lhs_minus_rhs",expression=row,value=str(eqs[-1])))
    if operation=="auto": operation="solve" if "=" in text else "calculate"
    out = dict(expression=text,operation=operation,domain=domain)
    x = s.Symbol(variable)
    a = eqs[0]
    if operation=="_predicate":
        if len(eqs)!=1 or a.free_symbols-{x}: raise ValueError("Équation en x attendue")
        return s.Poly(a,x,domain=s.QQ)
    if operation=="solve":
        syms = sorted(set().union(*(v.free_symbols for v in eqs)),key=str)
        if _steps is not None:
            branch="identity" if not syms else ("polynomial" if len(syms)==len(eqs)==1 else "linear_system")
            _steps.append(dict(action="branch",path=branch,variables=list(map(str,syms))))
        if not syms:
            return dict(out,identity=all(s.simplify(v)==0 for v in eqs),variables=sorted(names))
        if len(syms)==1 and len(eqs)==1:
            x = syms[0]
            p = s.Poly(a,x)
            if p.degree()>4 or not all(v.is_Rational for v in p.all_coeffs()):
                raise ValueError("Équation rationnelle de degré 1 à 4 requise")
            roots = p.all_roots(radicals=p.degree()<=2)
            sols = [{str(x):str(r)} for r in dict.fromkeys(roots) if domain=="complex" or r.is_real]
            return dict(out,solutions=sols,variables=sorted(names))
        ans = s.linsolve(eqs,syms)
        return dict(out,solutions=[{str(k):str(v) for k,v in zip(syms,row)} for row in ans],
                    variables=sorted(names),parametric=any(v.free_symbols for row in ans for v in row))
    if len(rows)!=1 or "=" in text: raise ValueError("Expression unique attendue")
    if operation in ("expand","factor") and len(a.free_symbols)>4:
        raise ValueError("Maximum 4 variables pour développer ou factoriser")
    if operation=="derive": a=s.diff(a,x)
    elif operation=="expand": a=s.expand(a)
    elif operation=="factor": a=s.factor(a)
    elif operation!="calculate": raise ValueError("Opération inconnue")
    out["result"]=str(a)
    if not a.free_symbols and a.is_real:
        f=float(a.evalf())
        if math.isfinite(f): out["approx"]=f
    return out

def core_search(text, n, attempts=1000):
    """TEP Core original avec vérification exacte et balayage de secours."""
    if type(n)!=int or not 1<=n<=10000 or type(attempts)!=int or not 1<=attempts<=10000:
        raise ValueError("Bornes 1..10000")
    if text.count("=")!=1 or ";" in text: raise ValueError("Équation en x attendue")
    poly=algebra(text,operation="_predicate")
    def check(k): return poly.eval(k)==0
    k=resoudre(check,n,attempts)
    method="tep_core.resoudre"
    if k is None:
        k=next((i for i in range(n) if check(i)),None)
        method="exhaustive"
    return dict(candidate=k,method=method,range=[0,n-1],verified=k is not None and algebra(text,{"x":k})["identity"])

def predict(y, x=None, at=None, degree=3):
    """Sélection chronologique, test final séparé, puis réajustement."""
    import numpy as np
    if not isinstance(y,list) or not 10<=len(y)<=50000 or type(degree)!=int or not 1<=degree<=4:
        raise ValueError("10 à 50000 observations, degré de 1 à 4")
    n=len(y)
    if x is None: x=list(range(n))
    if not isinstance(x,list) or len(x)!=n: raise ValueError("Dimensions incompatibles")
    for seq in (x,y):
        if any(type(v) not in (int,float) or not math.isfinite(v) or abs(v)>1e50 for v in seq):
            raise ValueError("Données numériques finies requises")
    X,Y=np.asarray(x,float),np.asarray(y,float)
    if np.any(np.diff(X)<=0): raise ValueError("x doit être strictement croissant")
    if at is None: at=X[-1]+np.median(np.diff(X))
    if not isinstance(at,(int,float,np.number)) or not math.isfinite(at): raise ValueError("Cible invalide")
    a,b=3*n//5,4*n//5
    def fit(d,end):
        model=np.polynomial.Polynomial.fit(X[:end],Y[:end],d)
        if not np.all(np.isfinite(model.coef)): raise ValueError("Modèle instable")
        return model
    scores=[]
    with np.errstate(all="raise"):
        for d in range(min(a-2,degree)+1):
            delta=fit(d,a)(X[a:b])-Y[a:b]
            scores.append(float(np.sqrt(np.mean(delta**2))))
        best=next(i for i,v in enumerate(scores) if v<=min(scores)+1e-12*max(abs(Y[:b]).max(),1e-100))
        test=fit(best,b)(X[b:])-Y[b:]
        baseline=float(np.sqrt(np.mean((Y[b:]-Y[b-1])**2)))
        rmse=float(np.sqrt(np.mean(test**2)))
        model=fit(best,n)
        warnings=[]
        if at<X[0] or at>X[-1]: warnings.append("Extrapolation hors observations")
        if rmse>=baseline: warnings.append("Aucun gain sur la dernière valeur connue")
        if abs(at-X[-1])>X[-1]-X[0]: warnings.append("Horizon éloigné")
        return dict(at=float(at),prediction=float(model(at)),degree=best,
                    coefficients_ascending=model.convert().coef.tolist(),validation_rmse=scores,
                    test_rmse=rmse,baseline_rmse=baseline,split=[a,b-a,n-b],warnings=warnings)

def inspect_image(source, read=True):
    """Mesures sur pixels, puis OCR local facultatif."""
    from PIL import Image,ImageOps,ImageStat
    if isinstance(source,(bytes,bytearray)): source=io.BytesIO(source)
    with Image.open(source,formats=["PNG","JPEG","BMP","WEBP"]) as im:
        if im.width*im.height>8000000: raise ValueError("Maximum 8 mégapixels")
        img=ImageOps.exif_transpose(im).convert("RGBA")
        white=Image.new("RGB",img.size,"white")
        white.paste(img,mask=img.getchannel("A"))
        g=white.convert("L")
    stats=ImageStat.Stat(g)
    mask=g.point(lambda v: 255 if v<128 else 0)
    out=dict(width=g.width,height=g.height,mean_gray=stats.mean[0],contrast=stats.stddev[0],
             dark_fraction=mask.histogram()[255]/(g.width*g.height),dark_bbox=mask.getbbox())
    if out["dark_bbox"]:
        import numpy as np
        pixels=np.asarray(mask,dtype=bool)
        mass=pixels.sum()
        for axis,key in enumerate(("x","y")):
            weights=pixels.sum(axis=axis)
            out["center_"+key]=float(weights @ np.arange(len(weights),dtype=float)/mass)
        l,t,r,b=out["dark_bbox"]
        out["fill_ratio"]=float(mass/((r-l)*(b-t)))
        out["dark_area"]=int(mass)
    if not read: return out
    exe=os.getenv("TEP_TESSERACT") or shutil.which("tesseract")
    if not exe and os.name=="nt":
        exe=r"C:\Program Files\Tesseract-OCR\tesseract.exe"
    if not exe: raise RuntimeError("Installer Tesseract OCR avec eng ou définir TEP_TESSERACT")
    if g.width<1000 and g.height<500:
        g=g.resize((g.width*2,g.height*2))
    buf=io.BytesIO()
    ImageOps.expand(ImageOps.autocontrast(g),20,255).save(buf,format="PNG")
    r=subprocess.run([exe,"stdin","stdout","-l","eng","--psm","7","-c",
        "tessedit_char_whitelist=0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ+-*/^()=."],
        input=buf.getvalue(),capture_output=True,timeout=20)
    if r.returncode: raise RuntimeError(r.stderr.decode(errors="replace")[-500:])
    text=r.stdout.decode().strip()
    return dict(out,transcription=text,needs_confirmation=True)

# V80 — Jeffrey Althot, principe TEP. Analyse locale uniquement.
def _number(v):
    return type(v) in (int, float) and abs(v) <= 1e10 and math.isfinite(v)


def _array(seq, n):
    import numpy as np
    if not isinstance(seq, list) or len(seq) != n or not all(map(_number, seq)):
        raise ValueError("Série numérique invalide ou taille incompatible")
    return np.asarray(seq, dtype=float)


def discover(y, x=None, inputs=None, at=None):
    """Comparer des bases parcimonieuses sans exécuter de formule fournie."""
    import numpy as np
    from itertools import combinations
    if not isinstance(y, list) or not 20 <= len(y) <= 5000:
        raise ValueError("Il faut 20 à 5000 observations ordonnées")
    n = len(y)
    target = _array(y, n)
    if inputs is not None and x is not None:
        raise ValueError("Choisir x ou inputs")
    if inputs is None:
        inputs = {"x": list(range(n)) if x is None else x}
    if not isinstance(inputs, dict) or not 1 <= len(inputs) <= 3:
        raise ValueError("Une à trois variables explicatives")
    if at is not None and _number(at) and list(inputs) == ["x"]:
        at = {"x": at}
    if at is not None and (not isinstance(at, dict) or set(at) != set(inputs)):
        raise ValueError("La cible doit préciser toutes les variables")
    fields, warnings = {}, []
    for k, seq in sorted(inputs.items()):
        if not re.fullmatch("[a-zA-Z][a-zA-Z0-9]{0,11}", k) or k in {"sin","cos","log","exp","sqrt","pi","y"}:
            raise ValueError("Nom de variable réservé ou invalide")
        u = _array(seq, n)
        if at is not None:
            v = _array([at[k]], 1)[0]
            if v < u.min() or v > u.max():
                warnings.append("Extrapolation pour "+k)
            u = np.append(u, v)
        fields[k] = u
    a, b = 3*n//5, 4*n//5
    bases = {"1": np.ones(len(u))}
    for k,u in fields.items():
        bases.update({k:u, k+"^2":u**2, k+"^3":u**3,
                      "sin("+k+")":np.sin(u), "cos("+k+")":np.cos(u)})
        if np.all(u[:a] > 1e-8):
            with np.errstate(all="ignore"):
                bases.update({"1/"+k:1/u, "sqrt("+k+")":np.sqrt(u), "log("+k+")":np.log(u)})
        if np.max(abs(u[:a])) <= 20:
            with np.errstate(over="ignore"):
                bases["exp("+k+")"] = np.exp(u)
    for i,j in combinations(fields,2):
        bases[i+"*"+j] = fields[i]*fields[j]
    names = list(bases)
    design = np.column_stack(list(bases.values()))
    candidates = []
    for size in range(3):
        for terms in combinations(range(1,len(names)),size):
            ids = [0,*terms]
            mat = design[:b,ids]
            if not np.isfinite(mat).all() or abs(mat).max()>1e40:
                continue
            scales = np.linalg.norm(mat[:a],axis=0)
            if np.any(scales==0): continue
            coef,_,rank,s = np.linalg.lstsq(mat[:a]/scales,target[:a],rcond=None)
            if rank<len(ids) or s[0]/s[-1]>1e8: continue
            coef /= scales
            rmse = float(np.sqrt(np.mean((mat[a:]@coef-target[a:b])**2)))
            candidates.append((rmse,ids,coef))
    candidates.sort(key=lambda row:row[0])
    tolerance = max(1e-12*abs(target[:a]).max(),0.02*candidates[0][0])
    score,ids,coef = min((r for r in candidates if r[0]<=candidates[0][0]+tolerance),
                         key=lambda r:(len(r[1]),r[0]))
    test = design[b:n,ids]
    if not np.isfinite(test).all() or abs(test).max()>1e40:
        raise ValueError("Modèle hors domaine sur le test")
    error = float(np.sqrt(np.mean((test@coef-target[b:])**2)))
    baseline = float(np.sqrt(np.mean((target[b:]-target[b-1])**2)))
    def formula(indices,c):
        return "y = "+str(float(c[0]))+"".join(f" {v:+.12g}*{names[i]}" for i,v in zip(indices[1:],c[1:]))
    if error>=baseline: warnings.append("Aucun gain sur la dernière valeur connue")
    result = dict(equation=formula(ids,coef),coefficients=dict(zip([names[i] for i in ids],coef.tolist())),
                  split=[a,b-a,n-b],validation_rmse=score,test_rmse=error,baseline_rmse=baseline,
                  candidate_count=len(candidates),warnings=warnings,
                  alternatives=[dict(equation=formula(i,c),validation_rmse=e)
                                for e,i,c in candidates[:4] if i!=ids][:3],
                  interpretation="Hypothèse empirique parmi les formes testées")
    if at is not None:
        row=design[-1,ids]
        if not np.isfinite(row).all() or abs(row).max()>1e40:
            raise ValueError("Cible hors domaine du modèle")
        result.update(at=at,prediction=float(row@coef))
    return result


def objects(image, scale=1, threshold=128, min_area=9):
    """Composantes connexes sombres. Coordonnées aux centres des pixels."""
    import numpy as np
    from PIL import Image, ImageOps
    from scipy import ndimage
    if not _number(scale) or scale<=0 or type(threshold)!=int or not 1<=threshold<=255:
        raise ValueError("Échelle ou seuil invalide")
    if type(min_area)!=int or min_area<1: raise ValueError("Aire minimale invalide")
    with Image.open(io.BytesIO(image),formats=["PNG","JPEG","BMP","WEBP"]) as im:
        if im.width*im.height>8000000: raise ValueError("Maximum 8 mégapixels")
        rgba=ImageOps.exif_transpose(im).convert("RGBA")
        white=Image.new("RGBA",rgba.size,"white")
        gray=np.asarray(Image.alpha_composite(white,rgba).convert("L"))
    labels,count=ndimage.label(gray<threshold,np.ones((3,3)))
    if count>20000: raise ValueError("Image trop fragmentée")
    areas=np.bincount(labels.ravel())
    keep=np.flatnonzero(areas[1:]>=min_area)+1
    if len(keep)>256: raise ValueError("Trop de composantes, augmenter min_area")
    boxes=ndimage.find_objects(labels)
    rows=[]
    if len(keep):
        centers=ndimage.center_of_mass(gray<threshold,labels,keep)
        for i,(cy,cx) in zip(keep,centers):
            sy,sx=boxes[i-1]
            w,h=sx.stop-sx.start,sy.stop-sy.start
            fill=float(areas[i]/(w*h))
            kind="indéterminée"
            if min(w,h)>=5:
                if fill>.96: kind="rectangle"
                elif .72<fill<.86: kind="ellipse possible"
            rows.append(dict(id=int(i),center_px=[float(cx),float(cy)],
                             bbox_px=[sx.start,sy.start,sx.stop,sy.stop],
                             width=w*scale,height=h*scale,area=int(areas[i])*scale**2,
                             fill=fill,shape=kind))
    return dict(objects=rows,scale=scale,size_px=list(rgba.size),
                interpretation="Silhouettes 2D, étiquettes géométriques indicatives")


def motion(points,dt=1,scale=1):
    """Ajustement cinématique 2D ou 3D, temps régulier, axes fournis."""
    import numpy as np
    if not _number(dt) or dt<1e-8 or not _number(scale) or scale<=0:
        raise ValueError("Pas de temps ou échelle invalide")
    if not isinstance(points,list) or not 10<=len(points)<=5000 or not isinstance(points[0],list):
        raise ValueError("10 à 5000 positions requises")
    dim=len(points[0])
    if dim not in (2,3): raise ValueError("Positions 2D ou 3D")
    pos=np.stack([_array(row,dim) for row in points])*scale
    n=len(pos)
    a,b=3*n//5,4*n//5
    t=np.arange(n+1)/n
    models=[]
    for degree in (1,2):
        X=np.vander(t,degree+1,increasing=True)
        c=np.linalg.lstsq(X[:a],pos[:a],rcond=None)[0]
        val=float(np.sqrt(np.mean((X[a:b]@c-pos[a:b])**2)))
        models.append((val,degree,X,c))
    val,d,X,c=models[int(models[1][0]+1e-12*abs(pos[:a]).max()<models[0][0])]
    test=float(np.sqrt(np.mean((X[b:n]@c-pos[b:])**2)))
    c=np.linalg.lstsq(X[:n],pos,rcond=None)[0]
    acc=2*c[2]/(n*dt)**2 if d==2 else np.zeros(dim)
    return dict(model="constant_velocity" if d==1 else "constant_acceleration",
                velocity_initial=(c[1]/(n*dt)).tolist(),acceleration=acc.tolist(),
                next_position=(X[n]@c).tolist(),dt=dt,scale=scale,
                validation_rmse=val,test_rmse=test,split=[a,b-a,n-b],
                interpretation="Cinématique ajustée, cause physique non établie")


def causal(treatment,y,randomized=False,strata=None):
    """Différence de moyennes standardisée par strate, IC de Welch approximatif."""
    import numpy as np
    from scipy.stats import t
    if type(randomized)!=bool or not isinstance(y,list) or not 8<=len(y)<=50000:
        raise ValueError("8 à 50000 observations et indicateur booléen requis")
    n=len(y)
    outcomes=_array(y,n)
    z=_array(treatment,n)
    if not np.isin(z,[0,1]).all() or len(np.unique(z))!=2:
        raise ValueError("Deux groupes 0 et 1 requis")
    groups=_array(strata,n) if strata is not None else np.zeros(n)
    levels=np.unique(groups)
    if len(levels)>100: raise ValueError("Maximum 100 strates")
    raw=float(outcomes[z==1].mean()-outcomes[z==0].mean())
    effect=variance=den=0.
    details=[]
    for level in levels:
        mask=groups==level
        control,treated=(outcomes[mask & (z==i)] for i in [0,1])
        if min(len(control),len(treated))<4:
            raise ValueError("Au moins quatre observations de chaque groupe par strate")
        w=float(mask.mean())
        delta=float(treated.mean()-control.mean())
        effect+=w*delta
        for values in (control,treated):
            term=float(w*w*values.var(ddof=1)/len(values))
            variance+=term
            den+=term**2/(len(values)-1)
        details.append(dict(stratum=float(level),control=len(control),treated=len(treated),difference=delta))
    interval=None
    if den>0:
        radius=float(t.ppf(.975,variance**2/den)*math.sqrt(variance))
        interval=[effect-radius,effect+radius]
    return dict(design="declared_randomized" if randomized else "observational",
                interpretation=("Effet estimé sous hypothèse de randomisation valide, unités indépendantes et absence d’interférence"
                                if randomized else "Association uniquement. Une cause ne peut être établie avec ces seules observations."),
                raw_difference=raw,adjusted_difference=effect,ci95=interval,groups=details,
                uncertainty="Welch approximatif" if interval else "Variance insuffisante pour estimer l’incertitude")


GUIDE="""TEP Unified V81 — Jeffrey Althot
Enregistrer sous TEP_Unified.py. Python 3.11 ou plus récent.
python -m pip install sympy numpy scipy pillow scikit-image trimesh
Pour lire du texte imprimé dans les images, installer également Tesseract avec eng.
Windows : définir TEP_TESSERACT si nécessaire (chemin de tesseract.exe).

python TEP_Unified.py "2x + 5 = 17"
python TEP_Unified.py "x+y=10;x-y=2"
python TEP_Unified.py --image equation.png
python TEP_Unified.py --observe photo.jpg
python TEP_Unified.py --track 01.png 02.png 03.png 04.png 05.png 06.png 07.png 08.png 09.png 10.png
--track mesure les pixels sombres (<128) dans des images ordonnées de même échelle.
Utiliser --feature center_y, center_x, dark_fraction, mean_gray, contrast, dark_area
ou fill_ratio. La série frames.nom_de_mesure est prolongée si la mémoire persiste.
Les points sont supposés équidistants dans le temps. La mesure rassemble tous les
pixels sombres, même si plusieurs objets sont présents.
python TEP_Unified.py --series 1 4 9 16 25 36 49 64 81 100
python TEP_Unified.py --memory session.sqlite3
python TEP_Unified.py --commands
python TEP_Unified.py --legacy status
python TEP_Unified.py --legacy hydro-contact --input exemple.json
python TEP_Unified.py --legacy verify
python TEP_Unified.py --extract V78_originale
python TEP_Unified.py --inventory
python TEP_Unified.py --self-test
python TEP_Unified.py --jsonl
python TEP_Unified.py --schema

Sans option, entrer une expression ou un objet JSON. Quitter avec :q.
Les images OCR nécessitent confirmation. Corriger le texte avant de le soumettre.
Les mesures d'image décrivent luminosité, contraste et zone sombre, sans identification
sémantique. Pour prévoir une mesure, collecter au moins dix valeurs dans une série.
Les modèles polynomiaux testent les 20 % finaux avant réajustement. Aucune garantie
hors échantillon. Les coefficients sont rangés de la constante au degré maximal.

En Python :
from TEP_Unified import Engine, run, legacy, inspect_image
print(run("x^2=9"))
print(run([1,4,9,16,25,36,49,64,81,100]))
# run(Path("equation.png").read_bytes()) avec from pathlib import Path
with Engine("projet.sqlite3") as e:
    print(e.run({"op":"calculate","text":"2*x+1","values":{"x":4}}))
    print(e.run({"op":"predict","y":list(range(10)),"at":12}))
    print(e.run({"op":"history"}))

IA : envoyer un objet JSON par ligne sur stdin avec --jsonl, lire une réponse par ligne.
Le schéma --schema décrit les paramètres de la fonction run. Le client hôte doit
appeler run ou démarrer le processus. Les chemins de fichiers et commandes historiques
sont réservés aux appels locaux de confiance. Employer une session par utilisateur.
Exemples :
{"op":"derive","text":"x^3+2x"}
{"op":"solve","text":"x^2+1=0","domain":"complex"}
{"op":"search","text":"x^2=49","n":100}
{"op":"record","series":"capteur","y":[1,4,9,16,25,36,49,64,81,100]}
{"op":"predict","series":"capteur","at":10}
{"op":"image","base64":"..."}
{"op":"track","series":"camera","feature":"center_x","base64":"..."}
{"op":"predict","series":"camera.center_x"}
{"op":"history","limit":5}

Mémoire SQLite intégrée en RAM par défaut, limitée aux 500 derniers calculs
et à 50000 points par série. --memory conserve les données dans un fichier
SQLite local non chiffré. Les pixels ne sont pas archivés. Les entrées de calcul
et les transcriptions peuvent contenir des données privées.
Notation : utiliser * entre variables, ^ pour les puissances, point décimal,
point-virgule entre équations. Les fonctions sqrt, abs, exp, log, sin, cos et
tan acceptent des arguments numériques. Pas de dénominateur symbolique.
Les commandes historiques copient les fichiers vérifiés de TEP_Adaptive dans un dossier temporaire.
Pour garder ses fichiers de travail, utiliser --extract et lancer engine_v78.py
dans le répertoire TEP_Adaptive extrait. Les limites de ACCEPTANCE_V78.json restent valides.
Ce programme ne constitue pas un bac à sable. Isoler les clients non fiables
dans un processus avec quotas de temps et de mémoire.
"""

GUIDE += """
V80 • Analyse sans commande de matériel
python TEP_Unified.py --input exemples/decouverte.json
python TEP_Unified.py --input exemples/causal.json
python TEP_Unified.py --objects exemples/objets.png
python TEP_Unified.py --motion exemples/chute/*.png --dt 0.1 --scale 0.01
Avec --motion, fournir au moins dix images triées, un objet sombre par image.
Utiliser une échelle en mètres par pixel et un intervalle en secondes pour obtenir
des accélérations en m/s². L’axe vertical des images est positif vers le bas.
Les opérations JSON discover, objects, motion et causal sont décrites dans README.md.
"""
OPS={"discover":"x y inputs at series","causal":"treatment y randomized strata",
     "objects":"base64 scale threshold min_area","motion":"points dt scale","auto":"text values domain","calculate":"text values domain","derive":"text values variable",
     "factor":"text values","expand":"text values","solve":"text values domain","search":"text n attempts",
     "predict":"x y at degree series","record":"series y","track":"series feature base64","image":"base64","observe":"base64",
     "history":"limit","status":""}

# V81 — Mémoire hybride TEP • Jeffrey Althot
MEMORY_OPS = {
    "remember":"key facts", "read":"key", "associate":"facts",
    "train":"key patterns", "reconstruct":"key cue",
    "trace":"key text values operation variable domain", "replay":"key",
    "memories":"", "forget":"key confirm"
}


def _digest(value):
    return hashlib.sha256(encode(value).encode("utf8")).hexdigest()


def _facts(data):
    if not isinstance(data,dict) or not 1 <= len(data) <= 64:
        raise ValueError("Il faut entre 1 et 64 attributs")
    for k,v in data.items():
        if not isinstance(k,str) or not k.strip() or len(k)>64:
            raise ValueError("Nom d'attribut invalide")
        if not (isinstance(v,str) and v.strip() and len(v)<=1024 or
                type(v) is bool or _number(v)):
            raise ValueError("Valeur d'attribut invalide")
    return data


def _pattern(row, holes=False):
    if not isinstance(row,list) or not 8<=len(row)<=256 or any(
            not ((holes and x is None) or (type(x) is int and x in (0,1))) for x in row):
        raise ValueError("Motif binaire de 8 à 256 bits attendu")
    return row


def _learn(patterns):
    """Apprentissage hebbien. Aucune ligne d'entraînement dans le journal."""
    import numpy as np
    if not isinstance(patterns,list) or not 1<=len(patterns)<=64:
        raise ValueError("Un à 64 motifs requis")
    hashes = [_digest(_pattern(row)) for row in patterns]
    if len(set(hashes))!=len(patterns) or len(set(map(len,patterns)))!=1:
        raise ValueError("Motifs distincts de même dimension requis")
    x = 2*np.array(patterns,dtype=np.int32)-1
    w = x.T @ x
    np.fill_diagonal(w,0)
    return dict(weights=w.tolist(),fingerprints=hashes)


def _reconstruct(model,cue):
    """Réseau de Hopfield discret, mises à jour asynchrones à indices fixes."""
    import numpy as np
    cue=_pattern(cue,True)
    w=np.asarray(model["weights"],dtype=np.int32)
    if w.shape!=(len(cue),len(cue)):
        raise ValueError("Dimension incompatible")
    known=[i for i,v in enumerate(cue) if v is not None]
    holes=[i for i,v in enumerate(cue) if v is None]
    if not known: return dict(status="insufficient",pattern=None)
    found={}
    diagnostics=[]
    for start in ([0,-1,1] if holes else [0]):
        state=np.array([start if v is None else 2*v-1 for v in cue],dtype=np.int32)
        def energy(): return -int(state @ w @ state)/2
        energies=[energy()]
        for _ in range(64):
            changed=False
            for i in holes:
                field=int(w[i] @ state)
                if field and state[i] != (1 if field>0 else -1):
                    state[i]=1 if field>0 else -1
                    changed=True
            energies.append(energy())
            if not changed: break
        complete=not changed and bool(np.all(state!=0))
        pattern=((state+1)//2).tolist() if complete else None
        digest=_digest(pattern) if complete else None
        recognized=digest in model["fingerprints"]
        if recognized: found[digest]=pattern
        diagnostics.append(dict(start=start,energy=energies,stable=not changed,
                                recognized=recognized))
    # Les empreintes valident les sorties après convergence. Elles ne guident pas le réseau.
    consensus=len(found)==1 and all(r["recognized"] for r in diagnostics)
    status="recognized" if consensus else ("ambiguous" if found else "unverified")
    return dict(status=status,pattern=next(iter(found.values())) if consensus else None,
                known=len(known),missing=len(holes),trials=diagnostics,
                interpretation="Accord des essais et empreinte connue, sans garantie d'unicité")


def _calculation(params):
    import sympy
    op=params.get("operation","auto")
    if op not in ("auto","calculate","solve","factor","derive","expand"):
        raise ValueError("Opération non reproductible")
    steps=[]
    result=algebra(**params,_steps=steps)
    steps.append(dict(action=result["operation"],result=result))
    return dict(params=params,steps=steps,result=result,engine=__version__,sympy=sympy.__version__)


def _memory(db,op,args):
    """Enregistrements distincts du journal circulaire V79, sans duplication des entrées."""
    key=args.get("key")
    if op not in ("associate","memories"):
        if not isinstance(key,str) or not re.fullmatch(r"[\w.-]{1,80}",key):
            raise ValueError("Clé invalide")
    def load(k):
        row=db.execute("SELECT kind,body,digest FROM tep81 WHERE id=?",(k,)).fetchone()
        if row is None: raise ValueError("Mémoire inconnue")
        kind,body,digest=row
        if not hmac.compare_digest(_digest([k,kind,body]),digest):
            raise ValueError("Empreinte de mémoire invalide")
        return kind,json.loads(body),digest
    def save(kind,value):
        body=encode(value)
        digest=_digest([key,kind,body])
        db.execute("BEGIN IMMEDIATE")
        if db.execute("SELECT count(*) FROM tep81").fetchone()[0]>=1000:
            raise ValueError("Limite de 1000 mémoires atteinte")
        try:
            db.execute("INSERT INTO tep81(id,kind,body,digest) VALUES(?,?,?,?)",
                       (key,kind,body,digest))
        except sqlite3.IntegrityError as err:
            raise ValueError("Clé déjà utilisée, choisir une nouvelle clé") from err
        return dict(key=key,kind=kind,sha256=digest)
    if op=="remember":
        return save("facts",_facts(args["facts"]))
    if op=="train":
        model=_learn(args["patterns"])
        return dict(save("hopfield",model),bits=len(model["weights"]),count=len(model["fingerprints"]))
    if op=="trace":
        trace=_calculation({k:v for k,v in args.items() if k!="key"})
        return dict(save("calculation",trace),**trace)
    if op=="memories":
        return dict(entries=[dict(key=k,kind=t,utc=u) for k,t,u in db.execute(
            "SELECT id,kind,utc FROM tep81 ORDER BY id")])
    if op=="associate":
        cue=_facts(args["facts"])
        matches=[]
        for (k,) in db.execute("SELECT id FROM tep81 WHERE kind='facts' ORDER BY id"):
            _,data,_=load(k)
            if all(field in data and encode(data[field])==encode(v) for field,v in cue.items()):
                matches.append(k)
        if len(matches)!=1:
            return dict(status="ambiguous" if matches else "unknown",candidates=matches)
        k=matches[0]
        return dict(status="unique_match",key=k,facts=load(k)[1])
    if op=="forget":
        if args.get("confirm")!=key: raise ValueError("Confirmer en répétant la clé")
        if db.execute("DELETE FROM tep81 WHERE id=?",(key,)).rowcount!=1:
            raise ValueError("Mémoire inconnue")
        return dict(deleted=key)
    kind,data,digest=load(key)
    if op=="read":
        if kind=="hopfield": raise ValueError("Utiliser reconstruct avec un indice")
        return dict(key=key,kind=kind,data=data,sha256=digest)
    if op=="reconstruct" and kind=="hopfield":
        return dict(key=key,**_reconstruct(data,args["cue"]))
    if op=="replay" and kind=="calculation":
        fresh=_calculation(data["params"])
        original=data["steps"]
        steps=fresh["steps"]
        diff=next((i for i,(a,b) in enumerate(zip(original,steps)) if a!=b),None)
        if diff is None and len(original)!=len(steps): diff=min(len(original),len(steps))
        return dict(key=key,verified=diff is None and fresh["result"]==data["result"],
                    first_difference=diff,environment_same=all(fresh[k]==data[k] for k in ("engine","sympy")),
                    steps=steps,result=fresh["result"],sha256=digest)
    raise ValueError("Type de mémoire incompatible")


OPS.update(MEMORY_OPS)
GUIDE += """
V81 • Mémoire hybride. Conserver la même session Engine ou utiliser --memory.
python TEP_Unified.py --memory essai.sqlite3 --jsonl < exemples/memoire.jsonl
{"op":"remember","key":"chat","facts":{"pelage":"gris","yeux":"verts"}}
{"op":"associate","facts":{"yeux":"verts"}}
{"op":"trace","key":"calcul","text":"2x+5=17"}
{"op":"replay","key":"calcul"}
{"op":"train","key":"motifs","patterns":[[1,0,1,0,0,1,0,1]]}
{"op":"reconstruct","key":"motifs","cue":[1,0,null,0,0,null,0,1]}
Les opérations mémorielles ne sont pas copiées dans history. Utiliser memories pour les lister.
"""

def schema():
    props={"op":{"type":"string","enum":list(OPS)}}
    for k in ("text","variable","series","base64","feature"): props[k]={"type":"string"}
    for k in ("x","y"): props[k]={"type":"array","items":{"type":"number"},"maxItems":50000}
    for k in ("n","attempts","degree","limit"): props[k]={"type":"integer"}
    props.update(domain={"enum":["real","complex"],"type":"string"},at={"type":"number"},
                 values={"type":"object","additionalProperties":{"type":"number"}})
    vector={"type":"array","items":{"type":"number"},"maxItems":50000}
    props.update(inputs={"type":"object","additionalProperties":vector,"maxProperties":3},
                 at={"anyOf":[{"type":"number"},props["values"]]},treatment=vector,strata=vector,
                 randomized={"type":"boolean"},points={"type":"array","items":dict(vector,minItems=2,maxItems=3),"maxItems":5000},
                 threshold={"type":"integer"},min_area={"type":"integer"},scale={"type":"number"},dt={"type":"number"})
    bits=dict(type="array",minItems=8,maxItems=256,items={"type":"integer","enum":[0,1]})
    props.update(key={"type":"string"},confirm={"type":"string"},operation={"type":"string"},
                 facts={"type":"object","additionalProperties":{"type":["string","number","boolean"]}},
                 patterns=dict(type="array",minItems=1,maxItems=64,items=bits),
                 cue=dict(bits,items={"enum":[0,1,None]}))
    return dict(name="tep",description=CREDIT+". Paramètres par opération "+encode(OPS),
                parameters=dict(type="object",properties=props,required=["op"],additionalProperties=False))

class Engine:
    def __init__(self,memory=":memory:"):
        self.db=sqlite3.connect(memory,timeout=10)
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS tep81(id TEXT PRIMARY KEY,kind TEXT NOT NULL,
            body TEXT NOT NULL,digest TEXT NOT NULL,utc TEXT DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS tep79_log(id INTEGER PRIMARY KEY AUTOINCREMENT,
            utc TEXT DEFAULT CURRENT_TIMESTAMP,request TEXT,response TEXT);
        CREATE TABLE IF NOT EXISTS tep79_series(name TEXT,idx INTEGER,val REAL,PRIMARY KEY(name,idx));
        """)
    def __enter__(self): return self
    def __exit__(self,*args): self.db.close()
    def run(self,request):
        if isinstance(request,(bytes,bytearray)):
            request={"op":"image","base64":base64.b64encode(request).decode()}
        if isinstance(request,list): request={"op":"predict","y":request}
        if isinstance(request,str): request={"op":"auto","text":request}
        if not isinstance(request,dict): raise ValueError("Objet JSON attendu")
        d=dict(request)
        op=d.pop("op","auto")
        if op not in OPS or set(d)-set(OPS[op].split()): raise ValueError("Requête inconnue")
        if op in MEMORY_OPS:
            with self.db:
                if op in ("associate","memories"): self.db.execute("BEGIN")
                return dict(_memory(self.db,op,d),credit=CREDIT,version=VERSION)
        if op=="track":
            feature=d.get("feature","center_x")
            if feature not in ("center_x","center_y","mean_gray","dark_fraction","dark_area","contrast","fill_ratio"):
                raise ValueError("Mesure inconnue")
            if len(d["base64"])>12000000: raise ValueError("Image trop grande")
            raw=base64.b64decode(d["base64"],validate=True)
            features=inspect_image(raw,False)
            if feature not in features: raise ValueError("Aucun pixel sombre")
            name=d["series"]
            if not isinstance(name,str) or not re.fullmatch(r'[\w.-]{1,32}',name): raise ValueError("Série invalide")
            name=name+"."+feature
            request=dict(op="track",series=name,feature=feature,sha256=hashlib.sha256(raw).hexdigest())
            d=dict(series=name,y=[features[feature]])
            op="record"
        with self.db:
            if op=="history":
                n=d.get("limit",10)
                if type(n)!=int or not 1<=n<=100: raise ValueError("Limite 1..100")
                rows=self.db.execute("SELECT * FROM tep79_log ORDER BY id DESC LIMIT ?",(n,))
                return dict(credit=CREDIT,history=[dict(id=i,utc=t,request=json.loads(q),response=json.loads(r)) for i,t,q,r in rows])
            if op=="status": return dict(credit=CREDIT,version=VERSION,release=__version__,core=CORE_VERSION,operations=list(OPS),legacy=list(LEGACY))
            if "series" in d or op=="record":
                name=d.pop("series","")
                if not isinstance(name,str) or not re.fullmatch(r'[\w.-]{1,64}',name): raise ValueError("Nom de série invalide")
                if op=="record":
                    vals=d["y"]
                    if not isinstance(vals,list) or not 1<=len(vals)<=50000 or any(type(v) not in (float,int) or not math.isfinite(v) or abs(v)>1e50 for v in vals):
                        raise ValueError("Mesures invalides")
                    self.db.execute("BEGIN IMMEDIATE")
                    start=self.db.execute("SELECT count(*) FROM tep79_series WHERE name=?",(name,)).fetchone()[0]
                    if start+len(vals)>50000: raise ValueError("Série pleine")
                    self.db.executemany("INSERT INTO tep79_series VALUES(?,?,?)",((name,start+i,v) for i,v in enumerate(vals)))
                    result=dict(series=name,count=start+len(vals))
                    if request["op"]=="track": result.update(observation=features)
                else:
                    if "y" in d: raise ValueError("Choisir y ou series")
                    d["y"]=[r[0] for r in self.db.execute("SELECT val FROM tep79_series WHERE name=? ORDER BY idx",(name,))]
            if op=="predict": result=predict(**d)
            elif op=="discover": result=discover(**d)
            elif op=="motion": result=motion(**d)
            elif op=="causal": result=causal(**d)
            elif op=="objects":
                encoded=d.pop("base64")
                if len(encoded)>12000000: raise ValueError("Image trop grande")
                raw=base64.b64decode(encoded,validate=True)
                request=dict(op=op,sha256=hashlib.sha256(raw).hexdigest(),**d)
                result=objects(raw,**d)
            elif op=="search": result=core_search(**d)
            elif op in ("image","observe"):
                if len(d["base64"])>12000000: raise ValueError("Image trop grande")
                raw=base64.b64decode(d["base64"],validate=True)
                request=dict(op=op,sha256=hashlib.sha256(raw).hexdigest())
                result=inspect_image(raw,op=="image")
            elif op!="record": result=algebra(operation=op,**d)
            result.update(credit=CREDIT,version=VERSION)
            self.db.execute("INSERT INTO tep79_log(request,response) VALUES(?,?)",(encode(request),encode(result)))
            self.db.execute("DELETE FROM tep79_log WHERE id <= (SELECT max(id)-500 FROM tep79_log)")
            return result

def run(request):
    with Engine() as e: return e.run(request)

def self_test(ocr=False):
    from PIL import Image,ImageDraw,ImageFont
    checks=[]
    def check(label,value):
        if not value: raise AssertionError(label)
        checks.append(label)
    check("commands",len(set(LEGACY))==64)
    standalone = not (ROOT/"V78.sha256").exists() and not (ROOT/"TEP_Adaptive").exists()
    if not standalone:
        files = [name for name,_ in historical_files()]
        check("V78 integrity",len(files)==1167)
        check("sources",sum(p.endswith(".py") for p in files)==288)
        check("legacy JSON",legacy("energy-demo")["accepted"])
    check("list",abs(run(list(range(10)))["prediction"]-10)<1e-9)
    check("exact",run("1/3+2/3")["result"]=="1")
    check("decimal",run("0,1+0,2")["result"]=="3/10")
    check("implicit",run("2x+5=17")["solutions"]==[{"x":"6"}])
    check("unicode",run("x²−9=0")["solutions"]==[{"x":"-3"},{"x":"3"}])
    check("real",not run("x^2+1=0")["solutions"])
    check("complex",len(run(dict(op="solve",text="x^2+1=0",domain="complex"))["solutions"])==2)
    check("system",run("x+y=10;x-y=2")["solutions"]==[dict(x="6",y="4")])
    check("contradiction",run("x=x+1")["identity"] is False)
    check("identity",run("x=x")["identity"])
    check("substitution",run(dict(text="x^2",values={"x":4}))["result"]=="16")
    check("sqrt",run("sqrt(81)")["result"]=="9")
    check("derive",run(dict(op="derive",text="x^3"))["result"]=="3*x**2")
    check("factor",run(dict(op="factor",text="x^2-1"))["result"]=="(x - 1)*(x + 1)")
    check("expand",run(dict(op="expand",text="(x+1)^2"))["result"]=="x**2 + 2*x + 1")
    check("core",run(dict(op="search",text="x^2=49",n=50))["candidate"]==7)
    check("core empty",run(dict(op="search",text="x=10",n=10,attempts=1))["candidate"] is None)
    for bad in ["__import__('sys')","1/0","2^99999","x/x","x=1=2","open(2)","x.__class__",
                dict(op="predict",y=[1]),dict(op="predict",y=[1]*10,x=[2]*10),dict(op="image",base64="!!")]:
        try: run(bad)
        except (ValueError,TypeError,SyntaxError): checks.append("reject "+str(bad))
        else: raise AssertionError(bad)
    with tempfile.TemporaryDirectory() as td:
        db=Path(td)/"memory.db"
        with Engine(db) as e:
            e.run(dict(op="record",series="s",y=[i*i for i in range(20)]))
            for i in range(10):
                im=Image.new("L",(100,60),255)
                ImageDraw.Draw(im).rectangle((2*i,10,2*i+10,20),fill=0)
                buf=io.BytesIO()
                im.save(buf,format="PNG")
                e.run(dict(op="track",series="a",base64=base64.b64encode(buf.getvalue()).decode()))
        with Engine(db) as e:
            check("history",len(e.run(dict(op="history",limit=20))["history"])==11)
            r=e.run(dict(op="predict",series="s"))
            check("quadratic",abs(r["prediction"]-400)<1e-8 and r["degree"]==2)
            check("test split",r["test_rmse"]<1e-8 and r["split"]==[12,4,4])
            check("tracking",abs(e.run(dict(op="predict",series="a.center_x"))["prediction"]-25)<1e-8)
            check("no pixels",len(encode(e.run(dict(op="history"))))<15000)
        if ocr:
            im=Image.new("L",(520,100),255)
            ImageDraw.Draw(im).text((20,10),"12 + 34 = 46",font=ImageFont.truetype("DejaVuSans.ttf",54),fill=0)
            f=Path(td)/"ocr.png"
            im.save(f)
            r=run(f.read_bytes())
            check("ocr",r["transcription"]=="12+34=46" and r["needs_confirmation"])
    import numpy as np
    x=np.linspace(.1,6,60)
    signal=(3+2*np.sin(x)-.5*x**2).tolist()
    r=run(dict(op="discover",x=x.tolist(),y=signal,at=7))
    check("mixed equation",set(r["coefficients"])=={"1","sin(x)","x^2"})
    check("unseen prediction",abs(r["prediction"]-(3+2*math.sin(7)-24.5))<1e-8)
    check("extrapolation warning",bool(r["warnings"]))
    changed=signal[:-12]+[500]*12
    q=run(dict(op="discover",x=x.tolist(),y=changed))
    check("test isolation",q["equation"]==r["equation"] and q["test_rmse"]>400)
    rng=np.random.default_rng(80)
    u=rng.uniform(-2,2,len(x))
    q=run(dict(op="discover",inputs={"u":u.tolist(),"t":x.tolist()},y=(4*u*x+1).tolist()))
    check("interaction",q["test_rmse"]<1e-8 and "t*u" in q["coefficients"])
    q=run(dict(op="discover",x=x.tolist(),y=(1/x+rng.normal(0,.001,len(x))).tolist()))
    check("noisy reciprocal",q["test_rmse"]<.01)
    with Engine() as e:
        e.run(dict(op="record",series="science",y=list(range(30))))
        check("memory discovery",e.run(dict(op="discover",series="science"))["test_rmse"]<1e-8)
    im=Image.new("L",(100,60),255)
    pen=ImageDraw.Draw(im)
    pen.rectangle((1,2,10,21),fill=0)
    pen.ellipse((30,12,60,42),fill=0)
    buf=io.BytesIO()
    im.save(buf,format="PNG")
    with Engine() as e:
        obs=e.run(dict(op="objects",base64=base64.b64encode(buf.getvalue()).decode(),scale=.5))
        check("separate components",len(obs["objects"])==2)
        check("scaled area",obs["objects"][0]["area"]==50)
        check("centroid",obs["objects"][0]["center_px"]==[5.5,11.5])
        check("pixel privacy","base64" not in encode(e.run(dict(op="history"))))
    q=run(dict(op="motion",points=[[i,3*i,5-4.905*(.1*i)**2] for i in range(40)],dt=.1))
    check("3D fall",abs(q["acceleration"][2]+9.81)<1e-9)
    check("next 3D position",abs(q["next_position"][2]-(5-4.905*16))<1e-9)
    check("straight motion",run(dict(op="motion",points=[[i,1] for i in range(20)]))["model"]=="constant_velocity")
    z=[0]*16+[1]*4+[0]*4+[1]*16
    g=[0]*20+[1]*20
    y=[10*(1-b)+a for a,b in zip(z,g)]
    q=run(dict(op="causal",treatment=z,y=y,strata=g))
    check("Simpson reversal",q["raw_difference"]<0 and q["adjusted_difference"]==1)
    check("observational only",q["design"]=="observational" and q["ci95"] is None)
    q=run(dict(op="causal",treatment=[0,1]*50,y=[i%5+3*(i%2) for i in range(100)],randomized=True))
    check("randomized interval",0<q["ci95"][0]<3<q["ci95"][1])
    for bad in (dict(op="causal",treatment=z,y=y,strata=z),dict(op="causal",treatment=z,y=y,randomized="yes"),
                dict(op="motion",points=[[1,2]]*10,dt=0),dict(op="discover",y=[1]*19),
                dict(op="discover",y=[1]*20,inputs={"bad()":[1]*20}),dict(op="replicate")):
        try: run(bad)
        except ValueError: checks.append("reject "+bad["op"])
        else: raise AssertionError(bad)
    with tempfile.TemporaryDirectory() as td:
        db=Path(td)/"test.sqlite3"
        p=[1,1,1,1,0,0,0,0]
        q=[1,1,0,0,1,1,0,0]
        cat=dict(pelage="gris ardoise",yeux="verts",patte="gauche")
        with Engine(db) as e:
            e.run(dict(op="remember",key="chat",facts=cat))
            e.run(dict(op="remember",key="chien",facts=dict(yeux="verts",pelage="noir")))
            e.run(dict(op="train",key="bank",patterns=[p,q]))
            for k,expr in enumerate(["2x+5=17","x+y=10;x-y=2","(1/3+2/3)^2","x²=9"]):
                tr=e.run(dict(op="trace",text=expr,key=str(k)))
                check("trace "+expr,len(tr["steps"])>2)
            check("no history duplication",not e.run(dict(op="history"))["history"])
            check("no raw patterns",set(json.loads(e.db.execute(
                "SELECT body FROM tep81 WHERE id='bank'").fetchone()[0]))=={"weights","fingerprints"})
        with Engine(db) as e:
            check("restart",e.run(dict(op="read",key="chat"))["data"]==cat)
            for field,state in [({"yeux":"verts"},"ambiguous"),({"patte":"gauche"},"unique_match"),({"yeux":"bleus"},"unknown")]:
                check(state,e.run(dict(op="associate",facts=field))["status"]==state)
            for k in range(4):
                check("replay "+str(k),e.run(dict(op="replay",key=str(k)))["verified"])
            def reconstruct(cue):
                return e.run(dict(op="reconstruct",key="bank",cue=cue))
            r=reconstruct([1,None,1,None,0,None,0,None])
            check("half pattern",r["pattern"]==p)
            check("energy",all(all(a>=b for a,b in zip(t["energy"],t["energy"][1:])) for t in r["trials"]))
            check("ambiguous cue",reconstruct([1,1,None,None,None,None,0,0])["status"]=="ambiguous")
            check("no cue",reconstruct([None]*8)["status"]=="insufficient")
            check("novel pattern",reconstruct([0]*8)["pattern"] is None)
            for bad in [dict(op="remember",key="chat",facts=cat),dict(op="train",key="bad",patterns=[p,p]),
                        dict(op="forget",key="chat",confirm="chien"),dict(op="replay",key="bank"),
                        dict(op="reconstruct",key="bank",cue=[1]*9),dict(op="trace",key="b",text="1/0")]:
                try: e.run(bad)
                except ValueError: checks.append("memory rejects "+bad["op"])
                else: raise AssertionError(bad)
            check("count",len(e.run(dict(op="memories"))["entries"])==7)
            with e.db: e.db.execute("UPDATE tep81 SET body='{}' WHERE id='chat'")
            try: e.run(dict(op="read",key="chat"))
            except ValueError: checks.append("tamper detection")
            else: raise AssertionError("tamper")
            check("delete",e.run(dict(op="forget",key="chat",confirm="chat"))["deleted"]=="chat")
            check("other intact",e.run(dict(op="read",key="chien"))["data"]["pelage"]=="noir")
    return dict(standalone=standalone,passed=len(checks),checks=checks,credit=CREDIT)

def memory_benchmark():
    """Comparer des reconstructions après fermeture et réouverture de la base."""
    import numpy as np
    rng=np.random.default_rng(81)
    rows=[]
    with tempfile.TemporaryDirectory() as temp:
        store=Path(temp)/"bench.sqlite3"
        for count in (2,4,8):
            stats={k:dict(missing=k,total=0,correct=0,wrong=0,abstained=0) for k in (16,32,48)}
            for bank in range(10):
                originals=rng.integers(0,2,(count,64)).tolist()
                name=f"bank{count}_{bank}"
                with Engine(store) as engine:
                    engine.run(dict(op="train",patterns=originals,key=name))
                with Engine(store) as engine:
                    for target in originals:
                        for k,row in stats.items():
                            for _ in range(4):
                                cue=target.copy()
                                for i in rng.choice(64,k,replace=False): cue[i]=None
                                answer=engine.run(dict(op="reconstruct",key=name,cue=cue))["pattern"]
                                row["total"]+=1
                                row["abstained" if answer is None else "correct" if answer==target else "wrong"]+=1
            rows.extend(dict(patterns=count,**row) for row in stats.values())
    return dict(credit=CREDIT,seed=81,dimension=64,results=rows,
                totals={key:sum(r[key] for r in rows) for key in ("total","correct","wrong","abstained")})


def main():
    for stream in (sys.stdout,sys.stdin):
        if hasattr(stream,"reconfigure"): stream.reconfigure(encoding="utf-8")
    p=argparse.ArgumentParser(description=CREDIT+" | --guide pour exemples et installation")
    group=p.add_mutually_exclusive_group()
    group.add_argument("text",nargs="?")
    for flag in ("guide","commands","inventory","schema","jsonl","self-test","memory-benchmark"):
        group.add_argument("--"+flag,action="store_true")
    for opt in ("image","observe","extract","legacy"):
        group.add_argument("--"+opt)
    group.add_argument("--series",type=float,nargs="+")
    group.add_argument("--track",nargs="+",metavar="IMAGE")
    group.add_argument("--objects",type=Path)
    group.add_argument("--motion",nargs="+")
    p.add_argument("--scale",type=float,default=1.)
    p.add_argument("--dt",type=float,default=1.)
    p.add_argument("--feature",default="center_x")
    p.add_argument("--input",type=Path)
    p.add_argument("--memory",default=":memory:")
    p.add_argument("--ocr-test",action="store_true")
    a=p.parse_args()
    if a.input and (a.text or a.jsonl or a.track or a.series or a.image or a.observe or a.motion or a.objects):
        p.error("--input seul ou avec --legacy")
    def show(result): print(encode(result),flush=True)
    try:
        if a.guide: print(GUIDE)
        elif a.commands: show(run({"op":"status"}))
        elif a.schema: show(schema())
        elif a.inventory:
            for name, content in historical_files(): print(len(content),name)
        elif a.extract: print(extract(a.extract))
        elif a.memory_benchmark: show(memory_benchmark())
        elif a.self_test: show(self_test(a.ocr_test))
        elif a.legacy: show(legacy(a.legacy,json.loads(a.input.read_text(encoding="utf-8-sig")) if a.input else None))
        else:
            with Engine(a.memory) as e:
                if a.input: show(e.run(json.loads(a.input.read_text(encoding="utf-8-sig"))))
                elif a.objects:
                    if a.objects.stat().st_size>9000000: raise ValueError("Image trop grande")
                    show(e.run(dict(op="objects",base64=base64.b64encode(a.objects.read_bytes()).decode(),scale=a.scale)))
                elif a.motion:
                    import glob
                    files=[]
                    for pattern in a.motion:
                        matches=[pattern] if Path(pattern).is_file() else sorted(glob.glob(pattern))
                        if not matches: raise ValueError("Image manquante "+pattern)
                        files.extend(matches)
                    if not 10<=len(files)<=5000: raise ValueError("10 à 5000 images")
                    points=[]
                    size=None
                    for f in files:
                        if Path(f).stat().st_size>9000000: raise ValueError("Image trop grande")
                        r=objects(Path(f).read_bytes())
                        if len(r["objects"])!=1 or (size and size!=r["size_px"]):
                            raise ValueError("Un objet et des dimensions constantes requis : "+f)
                        points.append(r["objects"][0]["center_px"])
                        size=r["size_px"]
                    show(e.run(dict(op="motion",points=points,dt=a.dt,scale=a.scale)))
                elif a.text: show(e.run(a.text))
                elif a.series: show(e.run(dict(op="predict",y=a.series)))
                elif a.image or a.observe or a.track:
                    files=a.track or [a.image or a.observe]
                    for path in files:
                        if Path(path).stat().st_size>9000000: raise ValueError("Image trop grande")
                        d=dict(op="image" if a.image else "observe",base64=base64.b64encode(Path(path).read_bytes()).decode())
                        if a.track: d.update(op="track",series="frames",feature=a.feature)
                        r=e.run(d)
                        if not a.track: show(r)
                    if a.track:
                        show(r)
                        if r["count"]>=10: show(e.run(dict(op="predict",series=r["series"])))
                    if a.image and sys.stdin.isatty():
                        correction=input("Retapez ou corrigez la formule pour calculer (vide = annuler) > ")
                        if correction.strip(): show(e.run(correction))
                else:
                    tty=sys.stdin.isatty() and not a.jsonl
                    if tty: print(CREDIT,"| formule, JSON ou :q")
                    while True:
                        if tty: print("TEP > ",end="",flush=True)
                        line=sys.stdin.readline()
                        if not line or (not a.jsonl and line.strip()==":q"): break
                        try:
                            if len(line)>12500000: raise ValueError("Ligne trop longue")
                            req=json.loads(line) if a.jsonl or line.lstrip().startswith("{") else line
                            show(dict(ok=True,data=e.run(req)))
                        except Exception as exc:
                            show(dict(ok=False,error=str(exc)[:500]))
        return 0
    except Exception as exc:
        show(dict(ok=False,error=str(exc)[:2000]))
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
