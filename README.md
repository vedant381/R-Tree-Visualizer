# R-Tree Visualizer

This project is a Python program to visualize R-Trees. It can generate:
1. A static image of the final R-Tree structure.
2. An animated GIF of the insertion process.
3. A visualization of the search process for a given rectangular area.

## Prerequisites

Before running the program, you need to install the required Python libraries from the `requirements.txt` file.

You can install them using pip:

```bash
pip install -r requirements.txt
```

## Usage

This project provides two ways to visualize the R-Tree: a web-based interactive visualizer and a command-line tool for generating static images and animations.

### 1. Interactive Web Visualizer

The web visualizer provides an interactive interface to add and delete points and see the R-Tree structure update in real-time.

To run the web application, use the following command:

```bash
uvicorn main:app --reload
```

Once the server is running, open your web browser and navigate to `http://127.0.0.1:8000` to access the visualizer.

### 2. Command-Line Usage

The program can also be controlled via the command line from `main.py` to generate various visualizations.

#### Generate a Static Visualization

This command will create a static PNG image of the R-Tree after inserting all the points from the default data file (`data/sample_points.json`).

```bash
python main.py static
```

The output will be saved to `output/static_tree.png`.

#### Generate an Insertion Animation

This command will create an animated GIF showing the step-by-step insertion of points.

```bash
python main.py animation
```

The output will be saved to `output/insertion_animation.gif`.

#### Generate a Search Visualization

This command will visualize the search process for a given rectangle. The search area is defined by `min_x min_y max_x max_y`.

```bash
python main.py search --search_rect 2 2 7 7
```

The output will be saved to `output/search_visualization.png`. The cyan dashed rectangle represents the search area, the highlighted bounding boxes are the nodes visited during the search, and the yellow circles are the points found within the search area.

#### Generate a Hierarchical Tree Visualization

This command will create a PNG image showing the hierarchical structure of the R-Tree.

```bash
python main.py tree
```

The output will be saved to `output/tree_structure.png`.

### Custom Data and Output

You can specify a custom data file and output directory using the `--data_file` and `--output_dir` arguments, respectively.

```bash
python main.py static --data_file path/to/your/data.json --output_dir path/to/your/output
