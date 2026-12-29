import OpenEXR, numpy as np, sys
def load(p):
    c = OpenEXR.File(p).channels()
    return (c["RGB"].pixels if "RGB" in c else np.stack([c[x].pixels for x in "RGB"], -1)).astype(np.float32)
def tone(x):  # ACES approche (Narkowicz) puis sRGB
    x = np.maximum(x, 0); y = (x*(2.51*x+.03))/(x*(2.43*x+.59)+.14); y = np.clip(y, 0, 1)
    return np.where(y <= .0031308, y*12.92, 1.055*y**(1/2.4)-.055)
def save(x, p, **k):
    from PIL import Image
    Image.fromarray((np.clip(x, 0, 1)*255+.5).astype(np.uint8)).save(p, **k)
if __name__ == "__main__":
    e = float(sys.argv[3]) if len(sys.argv) > 3 else 1
    save(tone(load(sys.argv[1])*e), sys.argv[2])
