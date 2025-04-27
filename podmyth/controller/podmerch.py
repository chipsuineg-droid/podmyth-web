class Product:
    def __init__(self,id,  name, price, sizes, description, carelabel, primaryImage, images, foldername):
        self.id = id
        self.name = name 
        self.price = price
        self.description = description
        self.carelabel = carelabel
        self.sizes = sizes.split(',')
        self.primaryImage = primaryImage
        self.images = images
        self.foldername =foldername
