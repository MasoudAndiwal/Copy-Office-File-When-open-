"""
Generate application icon for Backup Monitor
Creates a 64x64 blue folder with checkmark icon
"""

from PIL import Image, ImageDraw


def generate_icon():
    """Generate a simple blue folder with checkmark icon."""
    # Create a 64x64 image with transparent background
    size = 64
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    # Define colors
    folder_blue = (52, 152, 219)  # Nice blue color
    folder_dark = (41, 128, 185)  # Darker blue for depth
    checkmark_white = (255, 255, 255)  # White checkmark
    
    # Draw folder back flap (top part)
    flap_points = [
        (8, 16),   # Top left
        (24, 16),  # Flap top right
        (28, 20),  # Flap bottom right
        (8, 20),   # Bottom left
    ]
    draw.polygon(flap_points, fill=folder_dark)
    
    # Draw main folder body
    folder_points = [
        (8, 20),   # Top left
        (56, 20),  # Top right
        (56, 52),  # Bottom right
        (8, 52),   # Bottom left
    ]
    draw.polygon(folder_points, fill=folder_blue)
    
    # Add folder outline for definition
    draw.polygon(flap_points, outline=folder_dark, width=1)
    draw.polygon(folder_points, outline=folder_dark, width=2)
    
    # Draw checkmark
    # Checkmark is drawn as two lines forming a check shape
    checkmark_thickness = 4
    
    # Short line (bottom left to middle)
    check_points_1 = [
        (20, 36),
        (28, 44),
    ]
    draw.line(check_points_1, fill=checkmark_white, width=checkmark_thickness)
    
    # Long line (middle to top right)
    check_points_2 = [
        (28, 44),
        (44, 28),
    ]
    draw.line(check_points_2, fill=checkmark_white, width=checkmark_thickness)
    
    # Save as ICO file (Windows icon format)
    # ICO format supports multiple sizes, we'll include common sizes
    img.save('app_icon.ico', format='ICO', sizes=[(16, 16), (32, 32), (48, 48), (64, 64)])
    print("Icon generated successfully: app_icon.ico")


if __name__ == "__main__":
    generate_icon()
