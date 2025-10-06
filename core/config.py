from __future__ import annotations
from pathlib import Path
from typing import Optional, List
import json
from pydantic import BaseModel, Field, ValidationError


class UserSettings(BaseModel):
    name: str = "Kathan"
    preferred_salutations: List[str] = ["master", "sir", "Kathan"]
    class Location(BaseModel):
        city: str = "Ahmedabad"
        country: str = "India"
    location: Location = Location()
    primary_speaker_voiceprint: Optional[str] = None


class ModelSettings(BaseModel):
    class LLM(BaseModel):
        provider: str = "ollama"
        model: str = "llama3:8b"
        endpoint: str = "http://localhost:11434"

    class STT(BaseModel):
        provider: str = "whisper"
        model: str = "base"
        device: str = "cpu"

    class TTS(BaseModel):
        provider: str = "piper"
        voice: str = "en_US-amy-low"
        sample_rate: int = 22050

    class SER(BaseModel):
        provider: str = "opensmile-heuristic"
        model: Optional[str] = None

    class Vision(BaseModel):
        vlm: str = "llava"
        object_detector: str = "yolov5"

    llm: LLM = LLM()
    stt: STT = STT()
    tts: TTS = TTS()
    ser: SER = SER()
    vision: Vision = Vision()


class IntegrationSettings(BaseModel):
    class Spotify(BaseModel):
        client_id: str = ""
        client_secret: str = ""
        redirect_uri: str = "http://localhost:8080/callback"

    class OpenWeather(BaseModel):
        api_key: str = ""
        units: str = "metric"

    spotify: Spotify = Spotify()
    openweathermap: OpenWeather = OpenWeather()


class Paths(BaseModel):
    assets_dir: str = "./assets"
    sounds_dir: str = "./sounds"
    data_dir: str = "./data"
    logs_dir: str = "./data/logs"
    replay_dir: str = "./data/replay"


class ProactiveRule(BaseModel):
    id: str
    description: str
    enabled: bool = False
    permission_granted: bool = False


class AppConfig(BaseModel):
    user: UserSettings = UserSettings()
    paths: Paths = Paths()
    models: ModelSettings = ModelSettings()
    integrations: IntegrationSettings = IntegrationSettings()
    proactive_rules: List[ProactiveRule] = Field(default_factory=list)

    @staticmethod
    def config_path() -> Path:
        return Path("./config.json")

    @classmethod
    def load(cls) -> "AppConfig":
        path = cls.config_path()
        if path.exists():
            try:
                data = json.loads(path.read_text())
                return cls(**data)
            except ValidationError as e:
                raise SystemExit(f"Invalid config.json: {e}")
        # If user copy doesn't exist, fall back to template
        template = Path("./config.template.json")
        if template.exists():
            data = json.loads(template.read_text())
            return cls(**data)
        return cls()

    def get_rule(self, rule_id: str) -> Optional[ProactiveRule]:
        for rule in self.proactive_rules:
            if rule.id == rule_id:
                return rule
        return None

    def save(self) -> None:
        path = self.config_path()
        path.write_text(self.model_dump_json(indent=2))

