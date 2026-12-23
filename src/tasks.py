import json
from celery import Celery
from kombu.serialization import register


from pathlib import Path
from xml.etree import ElementTree

from constants import FILE_EXTENSIONS
import models


class PydanticSerializer(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, BaseModel):
            return obj.model_dump() | {"__type__": type(obj).__name__}
        else:
            return json.JSONEncoder.default(self, obj)


def pydantic_decoder(obj):
    if "__type__" in obj:
        if obj["__type__"] in dir(models):
            cls = getattr(models, obj["__type__"])
            return cls.parse_obj(obj)


def pydantic_dumps(obj):
    return json.dumps(obj, cls=PydanticSerializer)


def pydantic_loads(obj):
    return json.loads(obj, object_hook=pydantic_decoder)


register("pydantic", pydantic_dumps, pydantic_loads, content_type="application/x-pydantic", content_encoding="utf-8")

app = Celery("sim_t", broker="redis://localhost:6379")
app.conf.update(
    task_serializer="pydantic",
    result_serializer="pydantic",
    event_serializer="pydantic",
    accept_content=["application/json", "application/x-pydantic"],
    result_accept_content=["application/json", "application/x-pydantic"],
)


@app.task()
def read_input(item: Path, contents: dict[Path, ElementTree.ElementTree]):
    contents[item] = ElementTree.parse(item)
    return contents