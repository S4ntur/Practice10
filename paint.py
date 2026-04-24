import pygame

def main():
    pygame.init()
    screen = pygame.display.set_mode((800, 600))
    pygame.display.set_caption("Pygame Paint")
    clock = pygame.time.Clock()
    
    canvas = pygame.Surface(screen.get_size())
    canvas.fill((0, 0, 0))
    
    radius = 15
    color = (0, 0, 255) 
    tool = 'brush'      
    
    drawing = False
    start_pos = None
    last_pos = None
    
    while True:
        pressed = pygame.key.get_pressed()
        alt_held = pressed[pygame.K_LALT] or pressed[pygame.K_RALT]
        
        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                return
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_F4 and alt_held: return
                if event.key == pygame.K_ESCAPE: return
                
                #Tool selection
                if event.key == pygame.K_p: tool = 'brush'
                elif event.key == pygame.K_r: tool = 'rect'
                elif event.key == pygame.K_c: tool = 'circle'
                elif event.key == pygame.K_e: tool = 'eraser'
                
                #Color selection
                elif event.key == pygame.K_1: color = (255, 0, 0)     # Red
                elif event.key == pygame.K_2: color = (0, 255, 0)     # Green
                elif event.key == pygame.K_3: color = (0, 0, 255)     # Blue
                elif event.key == pygame.K_4: color = (255, 255, 0)   # Yellow
                elif event.key == pygame.K_5: color = (0, 255, 255)   # Cyan
                elif event.key == pygame.K_6: color = (255, 0, 255)   # Magenta
                elif event.key == pygame.K_7: color = (255, 255, 255) # White
                
                #Radius controls
                elif event.key == pygame.K_UP: radius = min(200, radius + 2)
                elif event.key == pygame.K_DOWN: radius = max(1, radius - 2)
                
                #Clear screen
                elif event.key == pygame.K_SPACE: canvas.fill((0, 0, 0))
            
            #Mouse Events
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1: # Left click begins drawing
                    drawing = True
                    start_pos = event.pos
                    last_pos = event.pos
            
            if event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1: # Left click release finalizes shapes
                    drawing = False
                    if tool == 'rect' and start_pos:
                        draw_rectangle(canvas, color, start_pos, event.pos, radius)
                    elif tool == 'circle' and start_pos:
                        draw_circle(canvas, color, start_pos, event.pos, radius)
            
            if event.type == pygame.MOUSEMOTION:
                if drawing:
                    if tool == 'brush':
                        draw_continuous_line(canvas, color, last_pos, event.pos, radius)
                        last_pos = event.pos
                    elif tool == 'eraser':
                        # Eraser simply draws a continuous line using the background color
                        draw_continuous_line(canvas, (0, 0, 0), last_pos, event.pos, radius)
                        last_pos = event.pos
        
        #Blit the permanent canvas onto the screen
        screen.blit(canvas, (0, 0))
        
        #Draw active shape previews (so they don't smear while dragging)
        if drawing and tool in ['rect', 'circle']:
            current_pos = pygame.mouse.get_pos()
            if tool == 'rect':
                draw_rectangle(screen, color, start_pos, current_pos, radius)
            elif tool == 'circle':
                draw_circle(screen, color, start_pos, current_pos, radius)
                
        #Draw a cursor to show the current tool size
        mouse_pos = pygame.mouse.get_pos()
        cursor_color = (150, 150, 150) if tool == 'eraser' else color
        pygame.draw.circle(screen, cursor_color, mouse_pos, radius, 1) # Outline only
        
        pygame.display.flip()
        clock.tick(60)

def draw_continuous_line(surface, color, start, end, radius):
    dx = start[0] - end[0]
    dy = start[1] - end[1]
    distance = max(abs(dx), abs(dy))
    
    if distance == 0:
        pygame.draw.circle(surface, color, start, radius)
        return

    for i in range(distance):
        x = int(start[0] - float(i) / distance * dx)
        y = int(start[1] - float(i) / distance * dy)
        pygame.draw.circle(surface, color, (x, y), radius)

def draw_rectangle(surface, color, start_pos, current_pos, thickness):
    """Calculates and draws a normalized rectangle."""
    # We must normalize the rect so width/height are positive, regardless of drag direction
    x1, y1 = start_pos
    x2, y2 = current_pos
    rect = pygame.Rect(min(x1, x2), min(y1, y2), abs(x1 - x2), abs(y1 - y2))
    
    # Fill if the thickness is greater than the bounds
    if thickness * 2 > rect.width or thickness * 2 > rect.height:
        pygame.draw.rect(surface, color, rect, 0)
    else:
        pygame.draw.rect(surface, color, rect, thickness)

def draw_circle(surface, color, start_pos, current_pos, thickness):
    """Calculates radius using Pythagorean theorem and draws a circle."""
    dx = current_pos[0] - start_pos[0]
    dy = current_pos[1] - start_pos[1]
    distance = int((dx**2 + dy**2) ** 0.5)
    
    # Fill if thickness exceeds radius
    draw_thickness = 0 if thickness >= distance else thickness
    pygame.draw.circle(surface, color, start_pos, distance, draw_thickness)

main()