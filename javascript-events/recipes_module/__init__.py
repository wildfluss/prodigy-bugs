from pathlib import Path

import prodigy
from prodigy.core import Controller, ControllerComponentsDict
from prodigy.components.stream import Stream, get_stream
from ..model import load_model
import spacy


CWD = Path(__file__).parent


@prodigy.recipe(
    "my.sentiment-refresh",
    dataset=("The dataset to save to", "positional", None, str),
    spacy_model=("Model to load", "positional", None, str),
    source=("Path to texts", "positional", None, Path),
)
def sentiment(dataset: str, spacy_model: str, source: Path) -> ControllerComponentsDict:
    """Annotate the sentiment of texts using different mood options."""
    nlp = load_model(spacy_model)  # load in the mock TextCat model
    stream = get_stream(source, rehash=True)  # load in the JSONL file
    stream.apply(add_options)  # add options to each task
    stream.apply(add_predictions, nlp=nlp)  # add predictions to each task

    return {
        "dataset": dataset,
        "stream": stream,
        "view_id": "blocks",
        "config": {
            "blocks": [
                {"view_id": "choice"},
                # Load custom Input for New Model Name
                {
                    "view_id": "html",
                    "html_template": (CWD / "sentiment-refresh.html").read_text(),
                },
            ],
            # Load custom JavaScript file.
            "javascript": (CWD / "sentiment-refresh.js").read_text(),
        },
        "event_hooks": {
            # add event handler endpoint at: `/event/refresh_model`
            "refresh_model": refresh_model_event_handler,

            # add event handler endpoint at: `/event/new_dataset`
            "new_dataset": new_dataset_event_handler
        },
    }


def refresh_model_event_handler(
    controller: Controller, *, example: dict, new_model_name: str
) -> dict:
    """A Recipe Event Hook Handler accepts the Prodigy Controller as
    the first positional argument and then any number of keyword arguments.
    In this case we'll pass the current example and return an updated
    example which we'll use to update the Prodigy UI in realtime.
    """
    new_nlp = load_model(new_model_name)
    # Remove the old _add_predictions function
    controller.stream._wrappers.pop()
    # Update the stream with predictions for the new model
    controller.stream = controller.stream.apply(add_predictions, nlp=new_nlp)
    # Update the current example reactively so the page doesn't need to be reloaded
    updated_example = add_predictions(iter([example]), nlp=new_nlp)
    return next(updated_example)


def new_dataset_event_handler(
    controller: Controller, *, example: dict, new_model_name: str
) -> dict:
    """A Recipe Event Hook Handler accepts the Prodigy Controller as
    the first positional argument and then any number of keyword arguments.
    In this case we'll pass the current example and return an updated
    example which we'll use to update the Prodigy UI in realtime.
    """
    new_nlp = load_model(new_model_name)
    # Remove the old _add_predictions function
    controller.stream._wrappers.pop()
    # Update the stream with predictions for the new model
    controller.stream = controller.stream.apply(add_predictions, nlp=new_nlp)
    # updated_example is a Generator 
    updated_example = add_predictions(iter([example]), nlp=new_nlp)
    # https://docs.python.org/3.12/library/functions.html#next
    return next(updated_example)


def add_options(stream):
    # Helper function to add options to every task in a stream
    options = [
        {"id": "happy", "text": "😀 happy"},
        {"id": "sad", "text": "😢 sad"},
        {"id": "angry", "text": "😠 angry"},
        {"id": "neutral", "text": "😶 neutral"},
    ]
    for task in stream:
        task["options"] = options
        yield task


def add_predictions(stream, nlp: spacy.Language):
    tuples = ((eg["text"], eg) for eg in stream)
    for doc, task in nlp.pipe(tuples, as_tuples=True):
        label = list(doc.cats.keys())[0]
        task["accept"] = [label]
        yield task
