"""Yuklangan fayllar uchun yo'llar: nomi har doim tasodifiy UUID (asl nom ishlatilmaydi)."""

import uuid


def _name(folder: str, extension: str) -> str:
    return f"{folder}/{uuid.uuid4().hex}{extension}"


def project_image_path(instance, filename: str) -> str:
    return _name("projects", _suffix(filename))


def avatar_path(instance, filename: str) -> str:
    return _name("profile", _suffix(filename))


def resume_path(instance, filename: str) -> str:
    return _name("resume", ".pdf")


def _suffix(filename: str) -> str:
    extension = "." + filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    return extension if extension in {".jpg", ".png", ".webp"} else ".jpg"
