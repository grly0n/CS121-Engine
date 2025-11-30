import pickle
from rustworkx import write_graphml

import PIL.Image

PIL.Image.MAX_IMAGE_PIXELS = None
import pandas as pd
import numpy as np


def visualize_graph(graph, scores):
    scores = pd.Series(scores.values())
    pd.set_option("display.float_format", "{:.7e}".format)
    print(scores.describe())
    scores = scores.to_numpy()
    print(pd.Series(scores / (np.median(scores) + scores)).describe())
    write_graphml(graph, "sfdp.graphml")


if __name__ == "__main__":
    with open("graph.pkl", "rb") as f:
        graph = pickle.load(f)
        scores = graph["scores"]
        graph = graph["graph"]
    visualize_graph(graph, scores)
