from .base import Post, Storage

try:
    from pymongo import MongoClient
except Exception:  # optional dependency
    MongoClient = None


class MongoDB(Storage):
    def __init__(self, connection_string: str, db_name: str = "go-news", collection_name: str = "posts") -> None:
        if MongoClient is None:
            raise RuntimeError("pymongo is not installed")
        self.client = MongoClient(connection_string)
        self.client.admin.command("ping")
        self.collection = self.client[db_name][collection_name]

    def posts(self) -> list[Post]:
        result = []
        for doc in self.collection.find({}):
            result.append(Post.from_dict(doc))
        return result

    def add_post(self, post: Post) -> None:
        self.collection.insert_one(post.to_dict())

    def update_post(self, post: Post) -> None:
        res = self.collection.update_one(
            {"ID": post.id},
            {"$set": post.to_dict()},
        )
        if res.matched_count != 1:
            raise ValueError("post not found")

    def delete_post(self, post: Post) -> None:
        res = self.collection.delete_one({"ID": post.id})
        if res.deleted_count != 1:
            raise ValueError("post not found")
