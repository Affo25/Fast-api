from pydantic import BaseModel, Field
from datetime import datetime
from typing import List, Optional, Literal


class AdditionalSettings(BaseModel):
    options_type: Optional[Literal["manual", "collection"]] = None
    options: List[str] = Field(default_factory=list)
    collection_name: Optional[str] = None
    element_name: Optional[str] = None


class PageElement(BaseModel):
    page_id: str
    type: str
    name: str
    key: str
    label: Optional[str] = None
    placeholder: Optional[str] = None
    required: bool = False
    no_duplicate: bool = False
    incremental: bool = False
    prefix: Optional[str] = None
    digits: int = 0
    default_value: Optional[str] = None
    maxlength: int = 0
    multiline: bool = False
    rows: int = 1
    priority: int = 0
    file_type: Optional[str] = None
    show_preview: bool = False
    multiple_files: bool = False
    style_css: Optional[str] = None
    enable_in_new: bool = False
    enable_in_list: bool = False
    enable_in_update: bool = False
    ui_width: Optional[str] = None
    additional_settings: Optional[AdditionalSettings] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
