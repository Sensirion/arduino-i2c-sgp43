import pathlib
import pickle
from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.linear_model import RidgeClassifier

from temperature_profile import Measurement


@dataclass
class Classifier:
    clf: RidgeClassifier
    categories: list[str]


def load_classifier(in_path: pathlib.Path) -> Classifier:
    """
    Load classifier from pickle.
    Make sure to import `Classifier` in the file where you use this function,
    else the loading of the classifier will fail.
    :param in_path: Path to the pickled classifier.
    """
    with in_path.open('rb') as f:
        return pickle.load(f)


def classify_measurement(classifier: Classifier,
                         measurement: Measurement) -> tuple[pd.DataFrame, dict[str, pd.DataFrame]]:
    """
    Calculate predicted classes for testing the classifier
    :returns A tuple with the predicted classes and a dictionary of the coefficients for each category
    """
    predictors_output = dict()

    y_predicted = pd.DataFrame(classifier.clf.predict(measurement.data), index=measurement.data.index)
    for i_c, category in enumerate(classifier.categories):
        if len(classifier.categories) <= 2:
            # For the case of two classes, we only get one classifier during training; thus, to still get two
            # predictor outputs, we flip the sign of the coefficients for the second class
            coef = (2 * i_c - 1) * classifier.clf.coef_[0]
            intercept = (2 * i_c - 1) * classifier.clf.intercept_[0]
        else:
            coef = classifier.clf.coef_[i_c]
            intercept = classifier.clf.intercept_[i_c]
        predictors_output[category] = pd.DataFrame(np.inner(coef, measurement.data) + intercept,
                                                   index=measurement.data.index)

    return y_predicted, predictors_output
