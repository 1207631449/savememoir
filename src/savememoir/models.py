"""Portable data model. Parsers supply facts, the writer adds prose."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone


class Serializable:
    def to_dict(self):
        return asdict(self)


@dataclass
class MemoirMeta(Serializable):
    game_id: str
    game_name: str
    game_version: str = ""
    save_name: str = ""
    protagonist: str = ""
    world_name: str = ""
    world_type: str = ""
    current_date_label: str = ""
    year: int = 1
    season: str = "spring"
    day: int = 1
    days_played: int = 0
    hours_played: float = 0
    money_current: int = 0
    money_total: int = 0
    language: str = "zh"
    style: str = "pastoral"
    generated_at: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )
    snapshot_count: int = 1
    ai_enhanced: bool = False
    ai_warnings: list[str] = field(default_factory=list)


@dataclass
class FactLedger(Serializable):
    protagonist: str
    world_name: str
    year: int
    season: str
    day: int
    money_total: int
    spouse: str = ""
    wedding_date: str = ""
    children: list[str] = field(default_factory=list)
    pet_name: str = ""
    completed_rooms: list[str] = field(default_factory=list)
    route: str = "in_progress"
    building_count: int = 0
    animal_count: int = 0
    deepest_mine: int = 0
    perfection_estimate: int = 0
    key_facts: list[str] = field(default_factory=list)


@dataclass
class MediaAttachment(Serializable):
    id: str
    filename: str
    rel_path: str
    timestamp_iso: str
    date_label: str
    caption: str
    source: str
    width: int = 0
    height: int = 0


@dataclass
class TimelineEvent(Serializable):
    id: str
    year: int
    season: str
    day: int
    sort_key: int
    date_label: str
    category: str
    title: str
    summary: str
    facts: dict = field(default_factory=dict)
    screenshots: list[MediaAttachment] = field(default_factory=list)


@dataclass
class Chapter(Serializable):
    id: str
    index: int
    era_label: str
    title: str
    subtitle: str = ""
    prose: str = ""
    highlights: list[str] = field(default_factory=list)
    events: list[TimelineEvent] = field(default_factory=list)
    screenshots: list[MediaAttachment] = field(default_factory=list)


@dataclass
class RelationshipNode(Serializable):
    id: str
    name: str
    display_name: str
    role: str
    points: int
    hearts: int
    max_hearts: int
    status: str
    romanceable: bool
    wedding_date: str
    gifts_this_week: int
    tier: str
    commentary: str = ""


@dataclass
class AnimalRecord(Serializable):
    name: str
    species: str
    display_species: str
    age_days: int
    friendship: int
    hearts: float
    happiness: int
    home: str


@dataclass
class FarmBuilding(Serializable):
    id: str
    building_type: str
    display_name: str
    x: int
    y: int
    w: int
    h: int
    under_construction: bool
    animals: list[AnimalRecord] = field(default_factory=list)


@dataclass
class FarmTile(Serializable):
    x: int
    y: int
    kind: str
    label: str
    detail: str = ""


@dataclass
class FarmMapData(Serializable):
    farm_type: str = ""
    farm_type_label: str = ""
    width: int = 80
    height: int = 65
    buildings: list[FarmBuilding] = field(default_factory=list)
    tiles: list[FarmTile] = field(default_factory=list)
    layer_counts: dict[str, int] = field(default_factory=dict)
    min_x: int = 0
    min_y: int = 0


@dataclass
class SkillStat(Serializable):
    id: str
    name: str
    level: int
    max_level: int
    xp: int
    professions: list[str]
    mastered: bool


@dataclass
class SnapshotPoint(Serializable):
    label: str
    year: int
    season: str
    day: int
    sort_key: int
    money_total: int
    money_current: int
    building_count: int
    animal_count: int
    friends_8plus: int
    crops_shipped: int
    hours_played: float


@dataclass
class Memoir(Serializable):
    meta: MemoirMeta
    fact_ledger: FactLedger
    chapters: list[Chapter] = field(default_factory=list)
    relationships: list[RelationshipNode] = field(default_factory=list)
    farm_map: FarmMapData = field(default_factory=FarmMapData)
    animals: list[AnimalRecord] = field(default_factory=list)
    skills: list[SkillStat] = field(default_factory=list)
    snapshots: list[SnapshotPoint] = field(default_factory=list)
    community_center: dict = field(default_factory=dict)
    stats_summary: dict = field(default_factory=dict)
    collection_summary: dict = field(default_factory=dict)
    shipping_breakdown: dict = field(default_factory=dict)
    badges: list[str] = field(default_factory=list)
    preface: str = ""
    epilogue: str = ""
    persona: dict = field(default_factory=dict)
    pets: list[dict] = field(default_factory=list)
    children: list[dict] = field(default_factory=list)
