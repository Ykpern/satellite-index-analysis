"""Compare multiple synthetic satellite scenes, aggregate NDVI coverage, identify missing pixels and calculate pixel-wise change where both scenes are valid."""
from vegetation_index import ndvi, fraction

def base_run(data):
    rows = []
    previous = None
    for scene in data['scenes']:
        values = ndvi(scene['nir'], scene['red'])
        valid = [v for row in values for v in row if v is not None]
        change = []
        if previous is not None:
            if len(values) != len(previous) or any((len(a) != len(b) for a, b in zip(values, previous))):
                raise ValueError('Scene dimensions differ')
            change = [b - a for row_a, row_b in zip(previous, values) for a, b in zip(row_a, row_b) if a is not None and b is not None]
        rows.append({'id': scene['id'], 'valid_pixels': len(valid), 'missing': sum((v is None for row in values for v in row)), 'mean_ndvi': round(sum(valid) / len(valid), 4) if valid else None, 'vegetated_fraction': fraction(values, data.get('threshold', 0.3)), 'mean_change': round(sum(change) / len(change), 4) if change else None})
        previous = values
    return {'scenes': rows}


from change_detection import analyze as engineering_analysis

def run(data):
    """Execute core and independent engineering analyses on a shared scenario."""
    report = base_run(data)
    return {**report, "engineering_analysis": engineering_analysis(data)}
