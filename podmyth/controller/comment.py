class Comment:
    def __init__(self, image, name, comment, date):
        self.image = image
        self.name= name
        self.comment =comment
        self.date = date
        from datetime import datetime
        if not self.date:
            self.date = ""
            return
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

        self.date = stamp
       
        