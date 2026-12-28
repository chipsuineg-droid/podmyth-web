class ArticlePatch:
    def __init__(self, id, title, content, image, date, category, author_name=None):
        from datetime import datetime
        self.id = id
        self.image = image
        self.title = title
        self.content = self.truncate_words(content)
        self.date = date
        self.date = self.convert_date()
        self.category = category
        self.author_name = author_name or "PodMyth Editorial"
    
    def convert_date(self):
        from datetime import datetime
        if not self.date:
            return ""
        delta = datetime.today() - self.date
        seconds = delta.seconds
        if delta.days >= 365:
            years = delta.days // 365
            stamp = f"{years} year{'s' if years != 1 else ''} ago"
        elif delta.days > 0:
            stamp = f"{delta.days} day{'s' if delta.days != 1 else ''} ago"
        elif seconds >= 3600:
            hrs = seconds // 3600
            stamp = f"{hrs} hour{'s' if hrs != 1 else ''} ago"
        elif seconds >= 60:
            mins = seconds // 60
            stamp = f"{mins} minute{'s' if mins != 1 else ''} ago"
        else:
            stamp = f"{seconds} seconds ago"
        return stamp
    
    def truncate_words(self, content):
        words = content.split()
        if len(words) > 50:
            return ' '.join(words[:50])
        return content

