import pygame
import numpy as np
import matplotlib.pyplot as plt
import control as ct

pygame.init()

# Set up the screen dimensions
screen_width = 640
screen_height = 480
screen = pygame.display.set_mode((screen_width, screen_height))
pygame.display.set_caption("Mathematical Coordinate System")

# Define colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (160, 160, 160)
RED = (255, 0, 0)
BLUE = (0, 0, 255)

# text
font = pygame.font.SysFont('arial', 20)


# Calculate the center of the screen
center_x = screen_width / 2
center_y = screen_height / 2


scale = 50

def to_axis_coords(x, y):
    return ( (x - center_x)/scale, -(y - center_y)/scale )

# Function to translate mathematical coordinates to Pygame coordinates
def to_pygame_coords(x, y):
    return (scale*x + center_x, -scale*y + center_y) # Pygame y is inverted from mathematical y

# Function to draw the axes
def draw_axes():

    # lines 
    for i in range(-10, 11):
        pygame.draw.line(screen, GRAY, to_pygame_coords(i, -screen_height/2), to_pygame_coords(i, screen_height/2), 1)
        pygame.draw.line(screen, GRAY, to_pygame_coords(-screen_width/2, i), to_pygame_coords(screen_width/2, i), 1)

    # X-axis
    pygame.draw.line(screen, BLACK, to_pygame_coords(-screen_width/2, 0), to_pygame_coords(screen_width/2, 0), 2)
    # Y-axis
    pygame.draw.line(screen, BLACK, to_pygame_coords(0, -screen_height/2), to_pygame_coords(0, screen_height/2), 2)



    # Origin point
    pygame.draw.circle(screen, BLACK, to_pygame_coords(0, 0), 5)


def draw_legend(x,y,items, title):
    pygame.draw.rect(screen, GRAY, (x,y,100,len(items)*22 + 25))
    
    
    text_surface = font.render(title, True, RED)
    text_rect = text_surface.get_rect(center=(x+50, y+10))
    screen.blit(text_surface, text_rect)

    ofset = 22
    for item in items:
        text_surface = font.render(str(item), True, RED)
        text_rect = text_surface.get_rect(center=(x+50, y+10+ofset))
        screen.blit(text_surface, text_rect)
        ofset += 22


# Game loop
running = True

circles = []
poles = []
roots = []

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                pos = to_axis_coords(*event.pos)
                s_pos = 0
                
                if abs(pos[0]) < 0.1: # snap to Im-axis
                    pos = (0, pos[1])
                    s_pos = pos[1]*1j

                if abs(pos[1]) > 0.1:
                    s_pos = pos[0] + pos[1]*1j
                    circles.append((screen, BLUE, (event.pos[0], screen_height - event.pos[1]), 5))
                    poles.append(s_pos.conjugate())

                else: # snap to real-axis
                    pos = (pos[0], 0)
                    s_pos = pos[0]
                
                poles.append(s_pos)
                circles.append((screen, BLUE, to_pygame_coords(*pos), 5))


                print(f"Mouse button {event.button} clicked at {to_axis_coords(event.pos[0], event.pos[1])}")
            if event.button == 3:
                pos = to_axis_coords(*event.pos)
                s_pos = 0

                if abs(pos[0]) < 0.1: # snap to Im-axis
                    pos = (0, pos[1])
                    s_pos = pos[1]*1j

                if abs(pos[1]) > 0.1:
                    s_pos = pos[0] + pos[1]*1j
                    circles.append((screen, RED, (event.pos[0], screen_height - event.pos[1]), 5))
                    roots.append(s_pos.conjugate())
                
                else: # snap to real-axis
                    pos = (pos[0], 0)
                    s_pos = pos[0] 
                
                roots.append(s_pos)
                circles.append((screen, RED, to_pygame_coords(*pos), 5))


    screen.fill(WHITE) # Clear screen with black

    draw_axes() # Draw the axes and origin

    for circle in circles:
        pygame.draw.circle(*circle)
    
    draw_legend(0,0, poles, "poles")

    draw_legend(screen_width-100,0, roots, "roots")

    pygame.display.flip()

pygame.quit()






def plot_system_from_poles(poles, roots=1, T=None, separate_plots=False):
    """
    Generates a Bode plot for a system with a given list of poles and a gain K.

    The transfer function is assumed to be of the form K / ((s-p1)*(s-p2)*...).

    Args:
        poles (list or array): A list of pole locations (complex or real).
        K (float, optional): The system gain. Defaults to 1.0.
    """
    
    # Calculate the denominator polynomial coefficients from the pole locations
    # The coeffs function returns coefficients from roots (poles)
    den_coeffs = []
    if poles:
        den_coeffs = np.poly(poles)
    else:
        den_coeffs = [1]
    
    # Numerator coefficients (just the gain K)
    num_coeffs = []
    if roots:
        num_coeffs = np.poly(roots)
    else:
        num_coeffs = [1]
    
    # Create the transfer function
    # The system is single-input, single-output (SISO) by default
    sys = ct.TransferFunction(num_coeffs, den_coeffs)
    
    print("Transfer Function:")
    print(sys)

    if separate_plots:
        # --- Separate Plots ---
        
        # Bode Plot
        plt.figure(figsize=(10, 6))
        ct.bode_plot(sys, dB=True)
        plt.suptitle('Bode Plot')
        
        # Nyquist Plot
        plt.figure(figsize=(6, 6))
        ct.nyquist_plot(sys) 
        plt.title('Nyquist Plot')
        plt.grid(True)
        
        # --- Generate Step Response Plot ---
        if len(den_coeffs) >= len(num_coeffs): # is proper
            plt.figure(figsize=(8, 4))
            # T (optional timepoints array) is automatically generated if T is None
            time, response = ct.step_response(sys, T=T)
            plt.plot(time, response)
            plt.title('Step Response')
            plt.xlabel('Time (seconds)')
            plt.ylabel('Amplitude')
            plt.grid(True)
        
    else:
        # --- Combined Plot ---
        plt.figure(figsize=(15, 10))
        plt.suptitle('System Analysis (Combined Plots)', fontsize=16)



        if len(den_coeffs) >= len(num_coeffs): # is proper
            ax_step = plt.subplot(2, 2, 1)
            # T (optional timepoints array) is automatically generated if T is None
            time, response = ct.step_response(sys, T=T)
            ax_step.plot(time, response)
            ax_step.set_title('Step Response')
            ax_step.set_xlabel('Time (seconds)')
            ax_step.set_ylabel('Amplitude')
            ax_step.grid(True)
        
        # Nyquist Plot (Subplot 2)
        ax_nyquist = plt.subplot(2, 2, 3)
        ct.nyquist_plot(sys, ax=ax_nyquist)
        ax_nyquist.set_title('Nyquist Plot')
        ax_nyquist.grid(True)

        # Bode Plots (Magnitude and Phase share width, using Subplots 3 & 4)
        ax_mag = plt.subplot(2, 2, 2)
        ax_phase = plt.subplot(2, 2, 4)
        ct.bode_plot(sys, dB=True, ax=(ax_mag, ax_phase))
        ax_mag.set_title('Bode Magnitude')
        ax_phase.set_title('Bode Phase')
        
        plt.tight_layout(rect=[0, 0.03, 1, 0.95]) # Adjust layout to prevent title overlap
        
    plt.show()


print(poles)
print(roots)

plot_system_from_poles(poles, roots)