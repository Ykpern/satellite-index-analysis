def ndvi(nir, red):
    if len(nir) != len(red):
        raise ValueError('Band dimensions')
    out = []
    for a, b in zip(nir, red):
        if len(a) != len(b):
            raise ValueError('Band dimensions')
        out.append([(x - y) / (x + y) if x + y else None for x, y in zip(a, b)])
    return out

def fraction(index, threshold=0.3):
    values = [x for row in index for x in row if x is not None]
    return sum((v >= threshold for v in values)) / len(values) if values else None
if __name__ == '__main__':
    v = ndvi([[0.6, 0.1]], [[0.2, 0.1]])
    print(v, fraction(v))
