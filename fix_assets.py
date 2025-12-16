import pygame
import os

pygame.init()
screen = pygame.display.set_mode((100, 100)) # Dummy screen

assets = [
    "assets/player.png",
    "assets/obstacle.png", 
    "assets/fanum_truck.png",
    "assets/grimace.png",
    "assets/powerup.png"
]

def fix_transparency(path):
    if not os.path.exists(path):
        print(f"File not found: {path}")
        return

    try:
        # Load image
        img = pygame.image.load(path).convert()
        
        # Create a new surface with alpha channel
        new_img = pygame.Surface(img.get_size(), pygame.SRCALPHA)
        new_img.fill((0,0,0,0)) # Transparent base
        
        # We assume top-left pixel is the background color to remove
        bg_color = img.get_at((0, 0))
        print(f"Processing {path} - Removing Color: {bg_color}")
        
        img.set_colorkey(bg_color)
        
        # Blit onto alpha surface (this effectively applies the colorkey fade)
        new_img.blit(img, (0, 0))
        
        # Save back
        pygame.image.save(new_img, path)
        print(f"Saved fixed {path}")
        
    except Exception as e:
        print(f"Error processing {path}: {e}")

if __name__ == "__main__":
    for asset in assets:
        fix_transparency(asset)
    pygame.quit()
