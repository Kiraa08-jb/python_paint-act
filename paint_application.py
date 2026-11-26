import tkinter as tk
from tkinter import colorchooser, filedialog, messagebox
from PIL import Image, ImageDraw, ImageTk

PEACH_BG = "#F3E8FF"      
PEACH_PANEL = "#E9D5FF"    
PEACH_BUTTON = "#C084FC"  
PEACH_HOVER = "#A855F7"    
TEXT_COLOR = "#3B0764"    
FONT_MAIN = ("Arial", 10, "bold")


CANVAS_WIDTH = 900
CANVAS_HEIGHT = 550

root = tk.Tk()
root.title("My Paint Application")
root.geometry("1080x790")
root.minsize(980, 720)
root.configure(bg=PEACH_BG)

canvas_frame = tk.Frame(
    root,
    bg=PEACH_BUTTON,
    padx=4,
    pady=4
)
canvas_frame.pack(padx=18, pady=(12, 8))

canvas = tk.Canvas(
    canvas_frame,
    width=CANVAS_WIDTH,
    height=CANVAS_HEIGHT,
    bg="white",
    cursor="cross",
    highlightthickness=0
)
canvas.pack()

image = Image.new(
    "RGB",
    (CANVAS_WIDTH, CANVAS_HEIGHT),
    "white"
)

draw = ImageDraw.Draw(image)
canvas_image = None

undo_stack = []
MAX_UNDO = 50

current_color = "black"
brush_size = 5
tool = "brush"

start_x = start_y = None
last_x = last_y = None
preview_shape = None

fill_shapes = tk.BooleanVar(value=True)


def save_undo_state():
    """Save the current drawing before an action."""

    undo_stack.append(image.copy())

    if len(undo_stack) > MAX_UNDO:
        undo_stack.pop(0)

    undo_button.config(state="normal")


def refresh_canvas():
    """Display the current image on the canvas."""

    global canvas_image

    canvas.delete("all")

    canvas_image = ImageTk.PhotoImage(image)

    canvas.create_image(
        0,
        0,
        anchor="nw",
        image=canvas_image
    )


def update_status():
    """Update the drawing information."""

    status_label.config(
        text=f"Tool: {tool.title()}     "
             f"Color: {current_color}     "
             f"Brush: {brush_size}px"
    )


def set_color(color):
    """Change the current drawing color."""

    global current_color, tool

    current_color = color
    tool = "brush"

    color_button.config(
        bg=current_color,
        activebackground=current_color
    )

    update_status()


def choose_color():
    """Open the color picker."""

    selected = colorchooser.askcolor(
        color=current_color,
        title="Choose a Drawing Color"
    )

    if selected and selected[1]:
        set_color(selected[1])


def set_tool(selected_tool):
    """Change the active drawing tool."""

    global tool

    tool = selected_tool

    update_status()


def change_brush_size(value):
    """Change brush size using the slider."""

    global brush_size

    brush_size = int(float(value))

    update_status()


def undo():
    """Undo the most recent drawing action."""

    global image, draw, preview_shape

    if not undo_stack:
        return

    image = undo_stack.pop()

    draw = ImageDraw.Draw(image)

    preview_shape = None

    refresh_canvas()

    if not undo_stack:
        undo_button.config(state="disabled")

    update_status()


def triangle_points(x1, y1, x2, y2):
    """Calculate the triangle coordinates."""

    top_x = (x1 + x2) / 2

    return [
        (top_x, y1),
        (x1, y2),
        (x2, y2)
    ]


def preview_shape_drawing(event):
    """Display a temporary shape while dragging."""

    global preview_shape

    if preview_shape is not None:
        canvas.delete(preview_shape)

    x1, y1 = start_x, start_y
    x2, y2 = event.x, event.y

    if tool == "line":

        preview_shape = canvas.create_line(
            x1, y1, x2, y2,
            fill=current_color,
            width=brush_size
        )

    elif tool == "rectangle":

        preview_shape = canvas.create_rectangle(
            x1, y1, x2, y2,
            outline=current_color,
            width=brush_size,
            fill=current_color if fill_shapes.get() else ""
        )

    elif tool == "oval":

        preview_shape = canvas.create_oval(
            x1, y1, x2, y2,
            outline=current_color,
            width=brush_size,
            fill=current_color if fill_shapes.get() else ""
        )

    elif tool == "triangle":

        points = triangle_points(
            x1, y1, x2, y2
        )

        flat_points = [
            coordinate
            for point in points
            for coordinate in point
        ]

        preview_shape = canvas.create_polygon(
            *flat_points,
            outline=current_color,
            width=brush_size,
            fill=current_color if fill_shapes.get() else ""
        )

def start_drawing(event):
    """Record the starting mouse position."""

    global last_x, last_y, start_x, start_y

    start_x, start_y = event.x, event.y

    last_x, last_y = event.x, event.y

    save_undo_state()


def draw_motion(event):
    """Draw while holding the left mouse button."""

    global last_x, last_y

    if tool in ("brush", "eraser"):

        color = "white" if tool == "eraser" else current_color

        canvas.create_line(
            last_x,
            last_y,
            event.x,
            event.y,
            fill=color,
            width=brush_size,
            capstyle=tk.ROUND,
            joinstyle=tk.ROUND,
            smooth=True
        )

        draw.line(
            (last_x, last_y, event.x, event.y),
            fill=color,
            width=brush_size
        )

        radius = brush_size / 2

        draw.ellipse(
            (
                event.x - radius,
                event.y - radius,
                event.x + radius,
                event.y + radius
            ),
            fill=color
        )

        last_x, last_y = event.x, event.y

    else:

        preview_shape_drawing(event)


def finish_drawing(event):
    """Save the completed drawing or shape."""

    global preview_shape

    if tool == "brush":

        if start_x == event.x and start_y == event.y:

            radius = brush_size / 2

            draw.ellipse(
                (
                    start_x - radius,
                    start_y - radius,
                    start_x + radius,
                    start_y + radius
                ),
                fill=current_color
            )

    elif tool == "eraser":

        if start_x == event.x and start_y == event.y:

            radius = brush_size / 2

            draw.ellipse(
                (
                    start_x - radius,
                    start_y - radius,
                    start_x + radius,
                    start_y + radius
                ),
                fill="white"
            )

    elif tool == "line":

        draw.line(
            (start_x, start_y, event.x, event.y),
            fill=current_color,
            width=brush_size
        )

    elif tool == "rectangle":

        draw.rectangle(
            (start_x, start_y, event.x, event.y),
            outline=current_color,
            fill=current_color if fill_shapes.get() else None,
            width=brush_size
        )

    elif tool == "oval":

        draw.ellipse(
            (start_x, start_y, event.x, event.y),
            outline=current_color,
            fill=current_color if fill_shapes.get() else None,
            width=brush_size
        )

    elif tool == "triangle":

        points = triangle_points(
            start_x,
            start_y,
            event.x,
            event.y
        )

        draw.polygon(
            points,
            fill=current_color if fill_shapes.get() else None,
            outline=current_color
        )

        if brush_size > 1:

            draw.line(
                points + [points[0]],
                fill=current_color,
                width=brush_size
            )

    if tool in ("line", "rectangle", "oval", "triangle"):

        preview_shape = None

        refresh_canvas()

    update_status()


def clear_canvas():
    """Clear the canvas after confirmation."""

    global image, draw, preview_shape

    answer = messagebox.askyesno(
        "Clear Canvas",
        "Are you sure you want to clear the entire canvas?"
    )

    if answer:

        save_undo_state()

        image = Image.new(
            "RGB",
            (CANVAS_WIDTH, CANVAS_HEIGHT),
            "white"
        )

        draw = ImageDraw.Draw(image)

        preview_shape = None

        refresh_canvas()


def open_image():
    """Open an existing image."""

    global image, draw

    file_path = filedialog.askopenfilename(
        title="Open an Image",
        filetypes=[
            ("Image Files", "*.png *.jpg *.jpeg *.bmp"),
            ("All Files", "*.*")
        ]
    )

    if not file_path:
        return

    try:

        opened_image = Image.open(file_path).convert("RGB")

        opened_image = opened_image.resize(
            (CANVAS_WIDTH, CANVAS_HEIGHT),
            Image.Resampling.LANCZOS
        )

        save_undo_state()

        image = opened_image

        draw = ImageDraw.Draw(image)

        refresh_canvas()

    except Exception as error:

        messagebox.showerror(
            "Open Error",
            f"Could not open image:\n{error}"
        )


def save_image():
    """Save the current drawing."""

    file_path = filedialog.asksaveasfilename(
        title="Save Your Drawing",
        defaultextension=".png",
        filetypes=[
            ("PNG Image", "*.png"),
            ("JPEG Image", "*.jpg"),
            ("Bitmap Image", "*.bmp")
        ]
    )

    if not file_path:
        return

    try:

        image.save(file_path)

        messagebox.showinfo(
            "Saved",
            f"Your drawing was saved successfully!\n\n{file_path}"
        )

    except Exception as error:

        messagebox.showerror(
            "Save Error",
            f"Could not save image:\n{error}"
        )


def make_button(parent, text, command, width=None):
    """Create a styled purple button."""

    return tk.Button(
        parent,
        text=text,
        command=command,
        width=width,
        bg=PEACH_BUTTON,
        fg=TEXT_COLOR,
        activebackground=PEACH_HOVER,
        activeforeground="white",
        font=FONT_MAIN,
        relief="flat",
        bd=0,
        padx=9,
        pady=6,
        cursor="hand2"
    )


toolbar = tk.Frame(
    root,
    bg=PEACH_PANEL,
    padx=8,
    pady=8
)

toolbar.pack(
    fill="x",
    padx=18,
    pady=(4, 6)
)

tool_row = tk.Frame(
    toolbar,
    bg=PEACH_PANEL
)

tool_row.pack(fill="x")

color_button = make_button(
    tool_row,
    "Choose Color",
    choose_color
)

color_button.pack(side="left", padx=3)

make_button(
    tool_row,
    "Brush",
    lambda: set_tool("brush")
).pack(side="left", padx=3)

make_button(
    tool_row,
    "Eraser",
    lambda: set_tool("eraser")
).pack(side="left", padx=3)

make_button(
    tool_row,
    "Line",
    lambda: set_tool("line")
).pack(side="left", padx=3)

make_button(
    tool_row,
    "Rectangle",
    lambda: set_tool("rectangle")
).pack(side="left", padx=3)

make_button(
    tool_row,
    "Oval",
    lambda: set_tool("oval")
).pack(side="left", padx=3)

make_button(
    tool_row,
    "Triangle",
    lambda: set_tool("triangle")
).pack(side="left", padx=3)

tk.Checkbutton(
    tool_row,
    text="Fill Shapes",
    variable=fill_shapes,
    bg=PEACH_PANEL,
    fg=TEXT_COLOR,
    activebackground=PEACH_PANEL,
    selectcolor=PEACH_BUTTON,
    font=FONT_MAIN
).pack(side="left", padx=(8, 3))


quick_color_row = tk.Frame(
    toolbar,
    bg=PEACH_PANEL
)

quick_color_row.pack(
    fill="x",
    pady=(8, 0)
)

tk.Label(
    quick_color_row,
    text="Quick Colors:",
    bg=PEACH_PANEL,
    fg=TEXT_COLOR,
    font=FONT_MAIN
).pack(side="left", padx=(2, 7))

quick_colors = [
    ("Black", "#000000"),
    ("Red", "#FF0000"),
    ("Blue", "#0000FF"),
    ("Green", "#008000"),
    ("Yellow", "#FFFF00"),
    ("Purple", "#8000FF")
]

for color_name, color_code in quick_colors:

    quick_button = tk.Button(
        quick_color_row,
        text=color_name,
        command=lambda chosen=color_code: set_color(chosen),
        bg=color_code,
        fg="white" if color_name != "Yellow" else "black",
        activebackground=color_code,
        font=("Arial", 9, "bold"),
        relief="flat",
        bd=0,
        padx=10,
        pady=5,
        cursor="hand2"
    )

    quick_button.pack(side="left", padx=3)

control_row = tk.Frame(
    toolbar,
    bg=PEACH_PANEL
)

control_row.pack(
    fill="x",
    pady=(8, 0)
)

tk.Label(
    control_row,
    text="Brush Size:",
    bg=PEACH_PANEL,
    fg=TEXT_COLOR,
    font=FONT_MAIN
).pack(side="left", padx=(3, 4))


size_slider = tk.Scale(
    control_row,
    from_=1,
    to=100,
    orient="horizontal",
    command=change_brush_size,
    length=220,
    bg=PEACH_PANEL,
    fg=TEXT_COLOR,
    troughcolor=PEACH_BUTTON,
    highlightthickness=0,
    font=("Arial", 9)
)

size_slider.set(5)

size_slider.pack(side="left", padx=3)


undo_button = make_button(
    control_row,
    "Undo",
    undo
)

undo_button.pack(side="left", padx=(12, 3))

undo_button.config(state="disabled")


make_button(
    control_row,
    "Clear",
    clear_canvas
).pack(side="left", padx=3)

make_button(
    control_row,
    "Open",
    open_image
).pack(side="left", padx=3)

make_button(
    control_row,
    "Save",
    save_image
).pack(side="left", padx=3)

status_label = tk.Label(
    root,
    text="Tool: Brush     Color: black     Brush: 5px",
    bg=PEACH_BG,
    fg=TEXT_COLOR,
    font=("Arial", 10, "bold"),
    anchor="w"
)

status_label.pack(
    fill="x",
    padx=22,
    pady=(0, 8)
)

canvas.bind(
    "<Button-1>",
    start_drawing
)

canvas.bind(
    "<B1-Motion>",
    draw_motion
)

canvas.bind(
    "<ButtonRelease-1>",
    finish_drawing
)
refresh_canvas()

root.mainloop()