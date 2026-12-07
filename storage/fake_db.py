from .base import Post, Storage


class FakeDB(Storage):
    """Фейковая БД в памяти. Используется для проверки API."""

    def __init__(self) -> None:
        self._posts = [
            Post(id=1, title="Test 1", content="Test 1 Content"),
            Post(id=2, title="Test 2", content="Test 2 Content"),
        ]

    def posts(self) -> list[Post]:
        return list(self._posts)

    def add_post(self, post: Post) -> None:
        self._posts.append(post)

    def update_post(self, post: Post) -> None:
        for i, item in enumerate(self._posts):
            if item.id == post.id:
                self._posts[i] = post
                return
        raise ValueError("post not found")

    def delete_post(self, post: Post) -> None:
        before = len(self._posts)
        self._posts = [item for item in self._posts if item.id != post.id]
        if len(self._posts) == before:
            raise ValueError("post not found")
