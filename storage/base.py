from dataclasses import dataclass


@dataclass
class Post:
    id: int = 0
    title: str = ""
    content: str = ""
    author_id: int = 0
    author_name: str = ""
    created_at: int = 0
    published_at: int = 0

    @classmethod
    def from_dict(cls, data: dict) -> "Post":
        # Поддержка ключей в стиле Go (ID) и snake_case.
        return cls(
            id=int(data.get("id", data.get("ID", 0)) or 0),
            title=str(data.get("title", data.get("Title", "")) or ""),
            content=str(data.get("content", data.get("Content", "")) or ""),
            author_id=int(data.get("author_id", data.get("AuthorID", 0)) or 0),
            author_name=str(data.get("author_name", data.get("AuthorName", "")) or ""),
            created_at=int(data.get("created_at", data.get("CreatedAt", 0)) or 0),
            published_at=int(data.get("published_at", data.get("PublishedAt", 0)) or 0),
        )

    def to_dict(self) -> dict:
        return {
            "ID": self.id,
            "Title": self.title,
            "Content": self.content,
            "AuthorID": self.author_id,
            "AuthorName": self.author_name,
            "CreatedAt": self.created_at,
            "PublishedAt": self.published_at,
        }


class Storage:
    """Интерфейс хранилища: общий для fake/postgres/mongo."""

    def posts(self) -> list[Post]:
        raise NotImplementedError

    def add_post(self, post: Post) -> None:
        raise NotImplementedError

    def update_post(self, post: Post) -> None:
        raise NotImplementedError

    def delete_post(self, post: Post) -> None:
        raise NotImplementedError
