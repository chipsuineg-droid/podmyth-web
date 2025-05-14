class ArticlePatch:
    def __init__(self,id, title, content, image, date, category):
        from datetime import datetime
        self.id = id
        self.image = image
        self.title = title
        self.content = self.truncate_words(content)
        self.date = date
        self.date = self.convert_date()
        self.category = category
    
    def convert_date(self):
        from datetime import datetime
        date = (datetime.today() - self.date).seconds
        days = (datetime.today() - self.date)
        if days.days > 366:
            stamp = f"{datetime.year - days.year} years ago"
        elif days.days > 0: 
            stamp = f"{days.days} days ago"
        elif date >= 3600:
            stamp = f"{date // 3600} hours ago"
        elif date >= 60:
            stamp = f"{date// 60} minutes ago"
        else:
            stamp = f"{date} seconds ago"
        return stamp
    
    def truncate_words(self, content):
        words = content.split()
        if len(words) > 50:
            return ' '.join(words[:50])
        return content

