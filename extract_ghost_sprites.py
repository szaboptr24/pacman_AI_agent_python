from PIL import Image
import os

def extract_ghost_sprites():
    """Extract ghost sprites from ghost_sprites_all.png"""
    
    # Load the ghost sprites image
    sprites_path = "ghost_sprites_all.png"
    if not os.path.exists(sprites_path):
        print(f"Error: {sprites_path} not found!")
        return
    
    try:
        # Open the image
        sprites = Image.open(sprites_path)
        print(f"Loaded ghost_sprites_all.png - Size: {sprites.size}")
        
        # Sprite specifications
        sprite_size = 14
        spacing = 2  # 2 pixels between sprites
        
        # Ghost colors (order from top to bottom)
        ghost_colors = ['red', 'pink', 'blue', 'yellow']
        
        # Columns to extract (1-indexed as specified, convert to 0-indexed)
        # Columns 1, 3, 5, 7 correspond to right, left, up, down
        columns_to_extract = [0, 2, 4, 6]  # 0-indexed
        direction_names = ['right', 'left', 'up', 'down']
        
        # Calculate column positions
        # Each column starts at: column_index * (sprite_size + spacing)
        for col_idx, direction in zip(columns_to_extract, direction_names):
            print(f"\nExtracting {direction} sprites from column {col_idx + 1}...")
            
            # Calculate x position of this column
            col_x = col_idx * (sprite_size + spacing)
            
            # Extract each ghost sprite from this column
            for ghost_idx, ghost_color in enumerate(ghost_colors):
                # Calculate y position of this ghost
                ghost_y = ghost_idx * (sprite_size + spacing)
                
                # Define crop area (left, top, right, bottom)
                left = col_x
                top = ghost_y
                right = col_x + sprite_size
                bottom = ghost_y + sprite_size
                
                # Extract the sprite
                ghost_sprite = sprites.crop((left, top, right, bottom))
                
                # Save the sprite with descriptive filename
                filename = f"ghost_{ghost_color}_{direction}.png"
                ghost_sprite.save(filename)
                
                print(f"  Extracted {filename} from ({left}, {top}) to ({right}, {bottom})")
        
        print("\nGhost sprite extraction complete!")
        print("Created files:")
        for direction in direction_names:
            for ghost_color in ghost_colors:
                print(f"- ghost_{ghost_color}_{direction}.png")
        
    except Exception as e:
        print(f"Error processing ghost_sprites_all.png: {e}")

def verify_extraction():
    """Verify that all expected ghost sprite files were created"""
    ghost_colors = ['red', 'pink', 'blue', 'yellow']
    directions = ['right', 'left', 'up', 'down']
    
    print("\nVerifying extracted files...")
    missing_files = []
    
    for direction in directions:
        for ghost_color in ghost_colors:
            filename = f"ghost_{ghost_color}_{direction}.png"
            if os.path.exists(filename):
                # Get file size info
                img = Image.open(filename)
                print(f"✓ {filename} - Size: {img.size}")
            else:
                missing_files.append(filename)
                print(f"✗ {filename} - NOT FOUND")
    
    if missing_files:
        print(f"\nWarning: {len(missing_files)} files are missing:")
        for file in missing_files:
            print(f"  - {file}")
    else:
        print(f"\n✓ All {len(ghost_colors) * len(directions)} ghost sprite files created successfully!")

if __name__ == "__main__":
    extract_ghost_sprites()
    verify_extraction()