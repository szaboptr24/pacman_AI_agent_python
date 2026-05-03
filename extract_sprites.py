from PIL import Image
import os

def extract_sprite_regions():
    """Extract specific regions from sprites.png"""
    
    # Load the sprites image
    sprites_path = "sprites.png"
    if not os.path.exists(sprites_path):
        print(f"Error: {sprites_path} not found!")
        return
    
    try:
        # Open the image
        sprites = Image.open(sprites_path)
        print(f"Loaded sprites.png - Size: {sprites.size}")
        
        # Extract region 1: Main map with food (224x248 from 0,0)
        map_with_food = sprites.crop((0, 0, 224, 248))
        map_with_food.save("map_with_food.png")
        print("Extracted map_with_food.png (224x248 from 0,0)")
        
        # Extract region 2: Map without food (224x248 from 228,0)
        map_without_food = sprites.crop((228, 0, 228 + 224, 248))
        map_without_food.save("map_without_food.png")
        print("Extracted map_without_food.png (224x248 from 228,0)")
        
        print("\nExtraction complete!")
        print("Created files:")
        print("- map_with_food.png")
        print("- map_without_food.png")
        
    except Exception as e:
        print(f"Error processing sprites.png: {e}")

if __name__ == "__main__":
    extract_sprite_regions()