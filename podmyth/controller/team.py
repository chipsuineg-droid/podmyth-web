class Team():
    __dict ={"image":"",
            "name": "",
            "surname":"",
            "position": "", 
            "bio":""
            }
                
    def __init__(self):
        self.founders = []
        import pandas as pd
        teamMembers = pd.read_csv("podmyth/controller/team.csv")
        for index, row in teamMembers.iterrows():
            self.__dict["image"] = row["image"]
            self.__dict["name"] = row["name"]
            self.__dict["surname"] = row["surname"]
            self.__dict["position"] = row["position"]
            self.__dict["bio"] = row["bio"]
            self.founders.append(self.__dict.copy())
    
    def getFounders(self):
        return self.founders
    
    def setFounder(self,image, name, surname, Position, bio):
        self.__dict["image"]=image
        self.__dict["name"]=name
        self.__dict["surname"] = surname
        self.__dict["position"]=Position
        self.__dict["bio"]=bio
    