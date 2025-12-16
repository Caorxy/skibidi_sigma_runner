from PIL import Image
import os

def clean_image(path):
    try:
        if not os.path.exists(path):
            print(f"File not found: {path}")
            return

        img = Image.open(path)
        img = img.convert("RGBA")
        datas = img.getdata()
        
        # Get background color from top-left pixel
        bg_color = img.getpixel((0, 0))
        
        newData = []
        for item in datas:
            # Check if pixel matches background color (with some tolerance maybe? strict for pixel art)
            if item[0] == bg_color[0] and item[1] == bg_color[1] and item[2] == bg_color[2]:
                newData.append((255, 255, 255, 0)) # Transparent
            else:
                newData.append(item)
        
        img.putdata(newData)
        img.save(path, "PNG")
        print(f"Cleaned {path} (BG Color: {bg_color})")
        
    except Exception as e:
        print(f"Failed to process {path}: {e}")

assets = [
    "assets/player.png",
    "assets/obstacle.png", 
    "assets/fanum_truck.png",
    "assets/grimace.png",
    "assets/powerup.png"
]

if __name__ == "__main__":
    for asset in assets:
        clean_image(asset)
