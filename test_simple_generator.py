"""Run with: python test_simple_generator.py"""
from simple_generator import TYPE_OPTIONS, COMPLEXITY_OPTIONS, generate_for_user

if __name__ == '__main__':
    count = 0
    for name in TYPE_OPTIONS:
        for level in COMPLEXITY_OPTIONS:
            out = generate_for_user(name, level)
            img = out['image']
            assert img.ndim == 3 and img.shape[2] == 3 and img.dtype.name == 'uint8'
            assert out['type'] == name and out['complexity'] == level
            count += 1
    print(f'{count} generation cases passed')
