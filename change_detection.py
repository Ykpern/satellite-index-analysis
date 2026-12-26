"""Pixel-level vegetation index change mask and mean delta."""

def index(nir,red):
    return (nir-red)/(nir+red) if nir+red else None
def analyze(data):
    changes=[]
    scenes=data["scenes"]
    for before,after in zip(scenes,scenes[1:]):
        values=[]
        for nr,rr,nn,rn in zip(before["nir"],before["red"],after["nir"],after["red"]):
            for a,b,c,d in zip(nr,rr,nn,rn):
                first,second=index(a,b),index(c,d)
                if first is not None and second is not None: values.append(second-first)
        changes.append({"from":before["id"],"to":after["id"],"valid_pixels":len(values),
                        "mean_change":sum(values)/len(values) if values else None,
                        "increased":sum(v>.100000001 for v in values),"decreased":sum(v<-.100000001 for v in values)})
    return {"changes":changes}
