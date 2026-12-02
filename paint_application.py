import tkinter as tk
from tkinter import colorchooser, filedialog, messagebox
from PIL import Image, ImageDraw, ImageTk

PEACH_BG = "#17A3DA"
PEACH_PANEL = "#4DBDE9"
PEACH_BUTTON = "#FFFFFF"
PEACH_HOVER = "#19B5F4"
TEXT_COLOR = "#000000"

FONT_MAIN = ("Arial", 9, "bold")

CANVAS_WIDTH = 900
CANVAS_HEIGHT = 550

root = tk.Tk()
root.title("My Paint Application")
root.configure(bg=PEACH_BG)

screen_width = root.winfo_screenwidth()
screen_height = root.winfo_screenheight()

window_width = min(screen_width - 20, 1000)
window_height = min(screen_height - 50, 850)

root.geometry(
    f"{window_width}x{window_height}+0+0"
)

root.minsize(280, 350)

image = Image.new(
    "RGB",
    (CANVAS_WIDTH, CANVAS_HEIGHT),
    "white"
)

draw = ImageDraw.Draw(image)

canvas_image = None

current_color = "black"
brush_size = 5
tool = "brush"

start_x = None
start_y = None

last_x = None
last_y = None

preview_shape = None

display_width = CANVAS_WIDTH
display_height = CANVAS_HEIGHT


def get_coordinates(event):

    canvas_width = max(canvas.winfo_width(), 1)
    canvas_height = max(canvas.winfo_height(), 1)

    x = event.x * CANVAS_WIDTH / canvas_width
    y = event.y * CANVAS_HEIGHT / canvas_height

    return (
        max(0, min(CANVAS_WIDTH - 1, int(x))),
        max(0, min(CANVAS_HEIGHT - 1, int(y)))
    )


def refresh_canvas(event=None):

    global canvas_image
    global display_width, display_height

    canvas_width = canvas.winfo_width()
    canvas_height = canvas.winfo_height()

    if canvas_width <= 1 or canvas_height <= 1:
        return

    display_width = canvas_width
    display_height = canvas_height

    resized = image.resize(
        (display_width, display_height),
        Image.Resampling.LANCZOS
    )

    canvas_image = ImageTk.PhotoImage(resized)

    canvas.delete("all")

    canvas.create_image(
        0,
        0,
        anchor="nw",
        image=canvas_image
    )


def choose_color():

    global current_color

    selected = colorchooser.askcolor(
        title="Choose Drawing Color"
    )

    if selected and selected[1]:

        current_color = selected[1]

        color_button.config(
            bg=current_color,
            activebackground=current_color,
            fg="white"
        )

        set_tool("brush")


def set_tool(selected_tool):

    global tool, preview_shape

    tool = selected_tool

    if preview_shape is not None:

        canvas.delete(preview_shape)
        preview_shape = None


def change_brush_size(value):

    global brush_size

    brush_size = max(1, int(float(value)))


def start_drawing(event):

    global last_x, last_y
    global start_x, start_y

    x, y = get_coordinates(event)

    start_x = x
    start_y = y

    last_x = x
    last_y = y

    if tool in ("brush", "eraser"):

        color = "white" if tool == "eraser" else current_color

        draw.ellipse(
            (
                x - brush_size // 2,
                y - brush_size // 2,
                x + brush_size // 2,
                y + brush_size // 2
            ),
            fill=color
        )

        canvas_x = event.x
        canvas_y = event.y

        canvas.create_oval(
            canvas_x - brush_size / 2,
            canvas_y - brush_size / 2,
            canvas_x + brush_size / 2,
            canvas_y + brush_size / 2,
            fill=color,
            outline=color
        )


def draw_motion(event):

    global last_x, last_y

    x, y = get_coordinates(event)

    if tool in ("brush", "eraser"):

        color = "white" if tool == "eraser" else current_color

        draw.line(
            (last_x, last_y, x, y),
            fill=color,
            width=brush_size
        )

        draw.ellipse(
            (
                x - brush_size // 2,
                y - brush_size // 2,
                x + brush_size // 2,
                y + brush_size // 2
            ),
            fill=color
        )

        canvas.create_line(
            last_x * display_width / CANVAS_WIDTH,
            last_y * display_height / CANVAS_HEIGHT,
            event.x,
            event.y,
            fill=color,
            width=max(
                1,
                brush_size * display_width / CANVAS_WIDTH
            ),
            capstyle=tk.ROUND,
            smooth=True
        )

        last_x = x
        last_y = y

    else:

        preview_shape_drawing(event)


def preview_shape_drawing(event):

    global preview_shape

    if preview_shape is not None:

        canvas.delete(preview_shape)

    sx = start_x * display_width / CANVAS_WIDTH
    sy = start_y * display_height / CANVAS_HEIGHT

    if tool == "line":

        preview_shape = canvas.create_line(
            sx,
            sy,
            event.x,
            event.y,
            fill=current_color,
            width=max(
                1,
                brush_size * display_width / CANVAS_WIDTH
            )
        )

    elif tool == "rectangle":

        preview_shape = canvas.create_rectangle(
            sx,
            sy,
            event.x,
            event.y,
            outline=current_color,
            width=max(
                1,
                brush_size * display_width / CANVAS_WIDTH
            )
        )

    elif tool == "oval":

        preview_shape = canvas.create_oval(
            sx,
            sy,
            event.x,
            event.y,
            outline=current_color,
            width=max(
                1,
                brush_size * display_width / CANVAS_WIDTH
            )
        )


def finish_drawing(event):

    global preview_shape

    if tool not in ("line", "rectangle", "oval"):
        return

    x, y = get_coordinates(event)

    if tool == "line":

        draw.line(
            (start_x, start_y, x, y),
            fill=current_color,
            width=brush_size
        )

    elif tool == "rectangle":

        draw.rectangle(
            (start_x, start_y, x, y),
            outline=current_color,
            width=brush_size
        )

    elif tool == "oval":

        draw.ellipse(
            (start_x, start_y, x, y),
            outline=current_color,
            width=brush_size
        )

    preview_shape = None

    refresh_canvas()


def clear_canvas():

    global image, draw, preview_shape

    answer = messagebox.askyesno(
        "Clear Canvas",
        "Are you sure you want to clear your drawing?"
    )

    if answer:

        image = Image.new(
            "RGB",
            (CANVAS_WIDTH, CANVAS_HEIGHT),
            "white"
        )

        draw = ImageDraw.Draw(image)

        preview_shape = None

        refresh_canvas()


def open_image():

    global image, draw

    file_path = filedialog.askopenfilename(
        filetypes=[
            ("Image Files", "*.png *.jpg *.jpeg *.bmp"),
            ("All Files", ".")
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

        image = opened_image

        draw = ImageDraw.Draw(image)

        refresh_canvas()

    except Exception as error:

        messagebox.showerror(
            "Open Error",
            str(error)
        )


def save_image():

    file_path = filedialog.asksaveasfilename(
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

        save_format = file_path.lower()

        if save_format.endswith((".jpg", ".jpeg")):

            image.save(
                file_path,
                format="JPEG",
                quality=95
            )

        elif save_format.endswith(".bmp"):

            image.save(
                file_path,
                format="BMP"
            )

        else:

            image.save(
                file_path,
                format="PNG"
            )

        messagebox.showinfo(
            "Saved Successfully",
            "Your drawing has been saved!"
        )

    except Exception as error:

        messagebox.showerror(
            "Save Error",
            str(error)
        )


def make_button(parent, text, command):

    return tk.Button(
        parent,
        text=text,
        command=command,
        bg=PEACH_BUTTON,
        fg=TEXT_COLOR,
        activebackground=PEACH_HOVER,
        activeforeground=TEXT_COLOR,
        font=FONT_MAIN,
        relief="flat",
        bd=0,
        padx=5,
        pady=7,
        cursor="hand2"
    )

main_frame = tk.Frame(
    root,
    bg=PEACH_BG
)

main_frame.pack(
    fill="both",
    expand=True,
    padx=6,
    pady=6
)


# TITLE

title_label = tk.Label(
    main_frame,
    text="MY PAINT APPLICATION",
    bg=PEACH_BG,
    fg=TEXT_COLOR,
    font=("Arial", 15, "bold")
)

title_label.pack(pady=(3, 7))

toolbar = tk.Frame(
    main_frame,
    bg=PEACH_PANEL,
    padx=5,
    pady=5
)

toolbar.pack(
    fill="x",
    pady=(0, 6)
)

button_frame = tk.Frame(
    toolbar,
    bg=PEACH_PANEL
)

button_frame.pack(fill="x")

for i in range(3):
    button_frame.grid_columnconfigure(i, weight=1)


color_button = make_button(
    button_frame,
    "Color",
    choose_color
)

color_button.grid(
    row=0,
    column=0,
    padx=3,
    pady=3,
    sticky="ew"
)


make_button(
    button_frame,
    "Brush",
    lambda: set_tool("brush")
).grid(
    row=0,
    column=1,
    padx=3,
    pady=3,
    sticky="ew"
)


make_button(
    button_frame,
    "Eraser",
    lambda: set_tool("eraser")
).grid(
    row=0,
    column=2,
    padx=3,
    pady=3,
    sticky="ew"
)


make_button(
    button_frame,
    "Line",
    lambda: set_tool("line")
).grid(
    row=1,
    column=0,
    padx=3,
    pady=3,
    sticky="ew"
)


make_button(
    button_frame,
    "Rectangle",
    lambda: set_tool("rectangle")
).grid(
    row=1,
    column=1,
    padx=3,
    pady=3,
    sticky="ew"
)


make_button(
    button_frame,
    "Oval",
    lambda: set_tool("oval")
).grid(
    row=1,
    column=2,
    padx=3,
    pady=3,
    sticky="ew"
)


make_button(
    button_frame,
    "Clear",
    clear_canvas
).grid(
    row=2,
    column=0,
    padx=3,
    pady=3,
    sticky="ew"
)


make_button(
    button_frame,
    "Open",
    open_image
).grid(
    row=2,
    column=1,
    padx=3,
    pady=3,
    sticky="ew"
)


make_button(
    button_frame,
    "Save",
    save_image
).grid(
    row=2,
    column=2,
    padx=3,
    pady=3,
    sticky="ew"
)

size_frame = tk.Frame(
    toolbar,
    bg=PEACH_PANEL
)

size_frame.pack(
    fill="x",
    pady=(5, 0)
)

tk.Label(
    size_frame,
    text="Brush Size",
    bg=PEACH_PANEL,
    fg=TEXT_COLOR,
    font=FONT_MAIN
).pack(side="left", padx=5)


size_slider = tk.Scale(
    size_frame,
    from_=1,
    to=30,
    orient="horizontal",
    command=change_brush_size,
    bg=PEACH_PANEL,
    fg=TEXT_COLOR,
    troughcolor=PEACH_BUTTON,
    highlightthickness=0,
    showvalue=True,
    sliderlength=18,
    width=12,
    bd=0
)

size_slider.set(5)

size_slider.pack(
    side="left",
    fill="x",
    expand=True,
    padx=5
)

canvas_frame = tk.Frame(
    main_frame,
    bg=PEACH_BUTTON,
    padx=3,
    pady=3
)

canvas_frame.pack(
    fill="both",
    expand=True
)


canvas = tk.Canvas(
    canvas_frame,
    bg="white",
    cursor="cross",
    highlightthickness=0,
    bd=0
)

canvas.pack(
    fill="both",
    expand=True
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

canvas.bind(
    "<Configure>",
    refresh_canvas
)

root.mainloop()