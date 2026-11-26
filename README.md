My Paint Application

A desktop Paint application built with Python, Tkinter and Pillow (PIL). It started from the sample source code given in class. I modified and enhanced it by adding the required features and customizing the user interface.

Tkinter creates the window, buttons, slider and drawing canvas.
Pillow (PIL) stores the drawing as an image so it can be edited, opened and saved.
How to Run
Install Python 3 and Visual Studio Code.
Install Pillow by running this command in the terminal:
pip install pillow
Open the folder in VS Code and run:
python paint_application.py
Original Features (from the sample code)
Freehand drawing with the mouse
Color picker
Brush size slider
Eraser
Line, Rectangle and Oval tools
Clear canvas
Open and Save image
Features I Implemented
#	Required Feature	Status
1	Bigger brush range (1 to 100)	Done
2	Undo button	Done
3	Filled shapes	Done
4	Extra shape tool (Triangle)	Done
5	Confirm before clearing	Done
6	Quick colors (six one-click colors)	Done
7	Customized user interface	Done
Modifications I Made to the Source Code
1. Bigger Brush Range

What I changed: In the original code the brush size slider only went from 1 to 30. I changed the to_ value so it goes up to 100.

python
# Original
size_slider = tk.Scale(toolbar, from_=1, to=30, ...)

# Modified
size_slider = tk.Scale(control_row, from_=1, to=100, ...)

Saved image matches the canvas: With thick brushes, Tkinter draws lines with round ends but Pillow draws them with flat ends, so the saved image looked different from the screen. To fix this, I also draw a filled circle at every mouse position on the Pillow image. A single click also leaves a round dot. The Pillow image is the same size as the canvas (900 x 550), so the saved file matches what is on screen.

python
radius = brush_size / 2
draw.ellipse(
    (event.x - radius, event.y - radius,
     event.x + radius, event.y + radius),
    fill=color
)
2. Undo Button

How it works: Before every action, the program saves a copy of the Pillow image in a list called undo_stack. When Undo is pressed, the last copy is taken out of the list and becomes the current image, then the canvas is refreshed. Because the whole image is restored, it undoes freehand strokes and shapes in the same way.

save_undo_state() is called in start_drawing(), clear_canvas() and open_image(), so Clear and Open can also be undone.
The stack keeps the last 50 actions (MAX_UNDO = 50).
The Undo button is disabled (greyed out) when there is nothing left to undo.
python
def save_undo_state():
    undo_stack.append(image.copy())
    if len(undo_stack) > MAX_UNDO:
        undo_stack.pop(0)
    undo_button.config(state="normal")

def undo():
    global image, draw, preview_shape
    if not undo_stack:
        return
    image = undo_stack.pop()
    draw = ImageDraw.Draw(image)
    preview_shape = None
    refresh_canvas()
    if not undo_stack:
        undo_button.config(state="disabled")
3. Filled Shapes

How it works: I added a Fill Shapes checkbox connected to a BooleanVar called fill_shapes. When it is ticked, rectangles, ovals and triangles are filled with the current color. When it is not ticked, only the outline is drawn.

On the canvas preview, I use fill=current_color (or "" for no fill).
On the Pillow image, I use fill=current_color (or None for no fill), so the saved file is filled too.
python
fill_shapes = tk.BooleanVar(value=True)

# preview (Tkinter)
fill=current_color if fill_shapes.get() else ""

# saved image (Pillow)
fill=current_color if fill_shapes.get() else None
4. Extra Shape Tool: Triangle

How it works: I added a Triangle button. The function triangle_points() calculates the three corners from the point where the mouse is pressed and the point where it is dragged to: the top is in the middle of the drag box, and the other two corners are at the bottom.

Preview: while dragging, canvas.create_polygon() shows a temporary triangle.
Saved: when the mouse is released, draw.polygon() draws the triangle on the Pillow image. If the brush size is bigger than 1, a border line is also drawn so the outline thickness matches the brush size.
python
def triangle_points(x1, y1, x2, y2):
    top_x = (x1 + x2) / 2
    return [(top_x, y1), (x1, y2), (x2, y2)]
5. Confirm Before Clearing

How it works: When Clear is pressed, messagebox.askyesno() shows a dialog with Yes and No buttons.

Yes: the canvas is cleared (and the old drawing is saved to the undo stack, so it can still be recovered).
No: nothing happens and the drawing stays.
python
answer = messagebox.askyesno(
    "Clear Canvas",
    "Are you sure you want to clear the entire canvas?"
)
if answer:
    save_undo_state()
    ...
6. Quick Colors (Six One-Click Colors)

How it works: I added a Quick Colors row with six buttons: Black, Red, Blue, Green, Yellow and Purple. Each button is the same color as the one it selects. Clicking one immediately calls set_color(), which changes the drawing color, switches the tool back to Brush, and updates the Choose Color button and the status bar.

The buttons are made with a loop over a list of names and color codes. lambda chosen=color_code: makes sure each button remembers its own color.

python
quick_colors = [
    ("Black", "#000000"), ("Red", "#FF0000"), ("Blue", "#0000FF"),
    ("Green", "#008000"), ("Yellow", "#FFFF00"), ("Purple", "#8000FF")
]

for color_name, color_code in quick_colors:
    tk.Button(quick_color_row, text=color_name, bg=color_code,
              command=lambda chosen=color_code: set_color(chosen), ...)
User Interface Customization
Purple color theme instead of the original peach palette: lavender background (#F3E8FF), soft purple toolbar (#E9D5FF), medium purple buttons (#C084FC), deeper purple hover color (#A855F7) and dark purple text (#3B0764). All the colors are stored as named constants at the top of the program, so the design can be changed in one place.
Larger, resizable window (1080 x 790) with a minimum size so the toolbar always fits.
Re-organized toolbar in three rows: drawing tools, quick colors, and brush size with Undo / Clear / Open / Save.
Status bar at the bottom that shows the current tool, color and brush size.
Hover color on the buttons (white text while pressed) and a flat button style.
Other Improvements
A single click with the brush or eraser now leaves a dot.
The Open dialog has an "All Files" option and uses higher quality (LANCZOS) resizing for opened images.
The Save message shows the file path where the drawing was saved.
Error messages are shown if an image cannot be opened or saved.

Paint Application UI

Summary

I enhanced the sample Paint Application by adding a larger brush range, Undo, filled shapes, a Triangle tool, a clear confirmation dialog and six quick-color buttons. I also customized the interface with a purple theme and a status bar. Pillow keeps the drawing data, so everything drawn on the canvas, including the new features, is saved correctly to the image file.
