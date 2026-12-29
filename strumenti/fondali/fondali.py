"""Fondale del gioco (gtvenice/fondali.png): la griglia dei fondali della laguna (dati/server-fondogrid.json, 75 m, dai punti della mappa del Comune), un grigio per casella:
metri sotto lo zero di Punta Salute = -2 + grigio x 0,05. Le caselle senza misura prendono la più vicina. Se cambia alzare ?v= in gtvenice.js (FON) e in GTV_ASSETS (app.js)."""
import json,base64,numpy as np
from PIL import Image
from scipy import ndimage as nd
R='/home/claude/clickvenice/'
g=json.load(open(R+'dati/server-fondogrid.json'));z=np.frombuffer(base64.b64decode(g['b64']),'u1').reshape(g['H'],g['W'])
m=z==255;z=z[tuple(nd.distance_transform_edt(m,return_distances=False,return_indices=True))]
Image.fromarray(z).save(R+'gtvenice/fondali.png');print({k:g[k] for k in g if k!='b64'},z.max())
