import cv2
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance
import random
from datetime import datetime, timedelta

def add_vintage_effect(image_path: str) -> Image.Image:
    img = Image.open(image_path).convert('RGB')
    
    effects = [
        grain_effect, sepia_effect, vignette_effect, scratch_effect,
        low_contrast, cold_effect, warm_effect, instant_camera,
        film_strip, double_exposure, color_leak, old_paper,
        blur_edges, pixelate, dust_and_scratches
    ]
    
    effect = random.choice(effects)
    img = effect(img)
    return img

def grain_effect(img: Image.Image) -> Image.Image:
    img_array = np.array(img)
    noise = np.random.normal(0, 25, img_array.shape).astype(np.uint8)
    noisy = cv2.add(img_array, noise)
    return Image.fromarray(noisy)

def sepia_effect(img: Image.Image) -> Image.Image:
    img_array = np.array(img)
    tr = [0.393, 0.769, 0.189]
    tg = [0.349, 0.686, 0.168]
    tb = [0.272, 0.534, 0.131]
    
    sepia = np.zeros_like(img_array)
    for i in range(3):
        sepia[:,:,0] += img_array[:,:,i] * tr[i]
        sepia[:,:,1] += img_array[:,:,i] * tg[i]
        sepia[:,:,2] += img_array[:,:,i] * tb[i]
    
    sepia = np.clip(sepia, 0, 255).astype(np.uint8)
    return Image.fromarray(sepia)

def vignette_effect(img: Image.Image) -> Image.Image:
    img_array = np.array(img).astype(float)
    rows, cols = img_array.shape[:2]
    
    X, Y = np.meshgrid(np.linspace(-1, 1, cols), np.linspace(-1, 1, rows))
    D = np.sqrt(X*X + Y*Y)
    mask = 1 - np.clip(D, 0, 1)
    mask = np.power(mask, 0.7)
    
    for i in range(3):
        img_array[:,:,i] *= mask
    
    return Image.fromarray(np.clip(img_array, 0, 255).astype(np.uint8))

def scratch_effect(img: Image.Image) -> Image.Image:
    img_array = np.array(img)
    height, width = img_array.shape[:2]
    
    for _ in range(random.randint(3, 10)):
        y = random.randint(0, height - 1)
        x_start = random.randint(0, width - 50)
        x_end = x_start + random.randint(20, 100)
        color = random.choice([255, 0])
        cv2.line(img_array, (x_start, y), (x_end, y), (color, color, color), random.randint(1, 2))
    
    return Image.fromarray(img_array)

def low_contrast(img: Image.Image) -> Image.Image:
    enhancer = ImageEnhance.Contrast(img)
    return enhancer.enhance(random.uniform(0.5, 0.8))

def cold_effect(img: Image.Image) -> Image.Image:
    r, g, b = img.split()
    b = b.point(lambda i: min(255, int(i * 1.3)))
    return Image.merge('RGB', (r, g, b))

def warm_effect(img: Image.Image) -> Image.Image:
    r, g, b = img.split()
    r = r.point(lambda i: min(255, int(i * 1.2)))
    g = g.point(lambda i: min(255, int(i * 1.1)))
    return Image.merge('RGB', (r, g, b))

def instant_camera(img: Image.Image) -> Image.Image:
    border = 30
    new_img = Image.new('RGB', (img.width + border*2, img.height + border*2), 'white')
    new_img.paste(img, (border, border))
    return new_img.filter(ImageFilter.GaussianBlur(radius=0.5))

def film_strip(img: Image.Image) -> Image.Image:
    height, width = img.height, img.width
    strip_height = height // 8
    
    img_array = np.array(img)
    img_array[:strip_height, :] = 0
    img_array[-strip_height:, :] = 0
    
    return Image.fromarray(img_array)

def double_exposure(img: Image.Image) -> Image.Image:
    img_array = np.array(img)
    noise = np.random.normal(0, 30, img_array.shape).astype(np.uint8)
    blended = cv2.addWeighted(img_array, 0.7, noise, 0.3, 0)
    return Image.fromarray(blended)

def color_leak(img: Image.Image) -> Image.Image:
    img_array = np.array(img).astype(float)
    height, width = img_array.shape[:2]
    
    for y in range(height):
        factor = 1 - (y / height) * 0.5
        img_array[y, :, 0] *= factor
    
    return Image.fromarray(np.clip(img_array, 0, 255).astype(np.uint8))

def old_paper(img: Image.Image) -> Image.Image:
    img_array = np.array(img).astype(float)
    img_array[:, :, 0] *= 1.2
    img_array[:, :, 1] *= 0.9
    img_array = np.clip(img_array, 0, 255)
    return Image.fromarray(img_array.astype(np.uint8))

def blur_edges(img: Image.Image) -> Image.Image:
    img_array = np.array(img)
    height, width = img_array.shape[:2]
    
    center_mask = np.zeros((height, width), dtype=np.float32)
    cv2.circle(center_mask, (width//2, height//2), min(width, height)//3, 1, -1)
    
    blurred = cv2.GaussianBlur(img_array, (21, 21), 0)
    blended = img_array * center_mask[:, :, np.newaxis] + blurred * (1 - center_mask[:, :, np.newaxis])
    
    return Image.fromarray(blended.astype(np.uint8))

def pixelate(img: Image.Image) -> Image.Image:
    small = img.resize((img.width // 8, img.height // 8), Image.NEAREST)
    return small.resize(img.size, Image.NEAREST)

def dust_and_scratches(img: Image.Image) -> Image.Image:
    img_array = np.array(img)
    height, width = img_array.shape[:2]
    
    for _ in range(random.randint(10, 30)):
        x = random.randint(0, width - 1)
        y = random.randint(0, height - 1)
        radius = random.randint(1, 3)
        cv2.circle(img_array, (x, y), radius, (0, 0, 0), -1)
    
    return Image.fromarray(img_array)

def get_random_old_date() -> str:
    start_date = datetime(1950, 1, 1)
    end_date = datetime(1999, 12, 31)
    time_between = end_date - start_date
    days_between = time_between.days
    
    random_days = random.randrange(days_between)
    random_date = start_date + timedelta(days=random_days)
    
    formats = ["%d.%m.%Y", "%B %d, %Y", "%d %b %Y", "%Y/%m/%d"]
    return random_date.strftime(random.choice(formats))