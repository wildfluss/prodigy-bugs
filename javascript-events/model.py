import spacy
from spacy.language import Language

# Mock spaCy Model utils, the same event logic can be
# applied to load models from disk
@Language.component("textcat_mocker_happy")
def textcat_mocker_happy(doc):
    doc.cats = {"happy": 0.9}
    return doc


@Language.component("textcat_mocker_sad")
def textcat_mocker_sad(doc):
    doc.cats = {"sad": 0.9}
    return doc


def load_model(model_name: str):
    # Load the mock model, you'd want to take
    # a model_path and do a standard `spacy.load()` instead
    nlp = spacy.blank("en")
    nlp.add_pipe(model_name)
    return nlp