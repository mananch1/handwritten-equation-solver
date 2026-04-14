# Math Equation Solver Web App

This is an interactive web application that allows users to seamlessly draw simple math equations (e.g. `1 + 1`, `4 * 3`, `(5+2)-1`) directly on an AI-powered drawing board. The drawn image is parsed on the backend using OpenCV contour tracking, and the individual symbols are recognized using a pre-trained Keras Deep Learning model. The backend then safely evaluates the mathematical expression and returns the solved output back to the user intuitively via the beautiful dynamically-styled frontend.

## Key Features
- **Frontend Canvas:** Sleek, dynamic glassmorphic interface boasting dark-mode elements and built-in Pen and Eraser switching.
- **Deep Learning Accuracy:** Predicts bounding-boxed handwritten characters mapping to digits `0-9` and mathematical operators logic `+ - / * !`. 
- **Computer Vision Pipeline:** Resizes arrays cleanly into `45x45` grayscale snippets with Adaptive Thresholding and inverse binaries directly imitating the original MNIST-like training set rules.
- **FastAPI Backend:** Extremely fast and efficient local REST API serving routing the whole infrastructure statically locally.

## Prerequisite Setup

Ensure you have [Python](https://www.python.org/downloads/) installed. The project runs optimally with dependencies placed in a virtual environment (`.venv`). 

1. Simply clone the files locally and navigate to the root repository.
2. Ensure you have the `equation-model.keras` in the root repository.
3. Install the dependencies properly matching the deployment environment:
```bash
pip install -r requirements.txt
```

## Running Locally

Once everything is installed securely, you can start up the backend server natively.

1. Start Uvicorn to run up the application (which exposes both the application logic and static frontend files natively):
```bash
uvicorn main:app --reload
```
2. Navigate immediately to natively browse your instance at:
[http://localhost:8000/](http://localhost:8000/)

## Using the Application
1. **Draw:** Leverage your mouse (or touchscreen) to visibly draw equation elements spaced apart horizontally properly inside the board. 
2. **Solve:** Tap the 'Solve' button! Give the backend a few moments, and the translated string alongside evaluated results will dynamically spawn below.
3. **Erase / Clear:** Made a mistake? Switch gracefully to the Eraser tool to wipe parts of the canvas, or press "Clear" to wipe the board fresh natively.
