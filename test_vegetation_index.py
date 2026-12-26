from vegetation_index import ndvi, fraction
v = ndvi([[3, 0, 1]], [[1, 0, 1]])
assert v == [[0.5, None, 0.0]] and fraction(v) == 0.5
print('NDVI tests passed')
