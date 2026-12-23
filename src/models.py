class ReadInput(BaseModel):
    item: Path
    contents: dict[Path, ElementTree.ElementTree]