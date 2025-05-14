class Comment:
    def __init__(self, image, name, comment, date):
        self.image = image
        self.name= name
        self.comment =comment
        self.date = date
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

        self.date = stamp
       
        