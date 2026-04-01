# Huffman & Shannon-Fano Coding Calculator

A desktop application built with `CustomTkinter` for information theory calculations.

## Features
- **Huffman Coding**: Generates optimal codes and builds a bottom-up tree.
- **Shannon-Fano Coding**: Generates codes using the top-down splitting method.
- **Tree Visualization**: Interactive visualization of the coding tree.
- **Metrics**: Calculates Entropy ($H$), Average Length ($L$), and Efficiency ($\eta$).
- **Dynamic Table**: Add and remove symbol rows as needed.
- **Auto-Normalization**: Enter frequencies or probabilities; the app handles normalization automatically.

## Requirements
- Python 3.7+
- `customtkinter` library

## Installation
1. Install the required package:
   ```bash
   pip install customtkinter
   ```

## How to Run
Run the `main.py` file:
```bash
python main.py
```

## Usage
1. Select the algorithm (Huffman or Shannon-Fano) from the sidebar.
2. Add rows for each symbol in your alphabet.
3. Enter the Symbol name and its Probability (or frequency).
4. Click **Calculate** to see the metrics and the tree visualization.
