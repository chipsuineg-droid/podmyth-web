class Team():
    __dict ={"image":"",
            "name": "",
            "surname":"",
            "position": "", 
            "bio":""
            }
                
    def __init__(self):
        self.founders = []
        self.__dict["image"]= "defualt.png"
        self.__dict["name"]= "Genius"
        self.__dict["surname"] = "Chipfupa"
        self.__dict["position"]="Chief Operating Officer"
        self.__dict["bio"]=""
        self.founders.append(self.__dict)
    
    def getFounders(self):
        return self.founders
    
    def setFounder(self,image, name, surname, Position, bio):
        self.__dict["image"]=image
        self.__dict["name"]=name
        self.__dict["surname"] = surname
        self.__dict["position"]=Position
        self.__dict["bio"]=bio
    