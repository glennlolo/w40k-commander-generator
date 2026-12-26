import random
import logging
import pprint
from comgen.enums import Race, Rank, Sex, Subtype
from comgen.portrait import Portrait

logger = logging.getLogger(__name__)

defaultParams = {
    "race": Race.astra.title,
    "sex": Sex.male.title,
    "subtype": Subtype.cadian.title,
    "rank": Rank.lieutenant.title,
}

class ComGen:
    """
    A class to generate a commanders portraits and names.
    
    """

    def __init__(self, options):
        """
        Generate commanders portraits and names based on the provided parameters.        
        
        Args:
            params (collection): Generation options provided
        
        Returns:
            list: Return a list of `ComGen` object containing all the commanders attributes 
        """
        self.portraits = []  #Each commanders portrait object

        params = self.getCommandersParams(options)

        self.generateCommanders(params)

    def generateCommanders(self, params):
        """
        Generate each commanders based on the provided parameters.
        
        Returns:
            dict: A dictionary containing the generated commander's attributes
        """
        #Generate the Commanders Portrait
        self.portraits = Portrait(params)
        

    def getCommandersParams(self, options):
        """
        Returns the Parameters for each commanders to generate.
        
        Args:
            options (collection): Generation options provided

        Returns:
            params (list): A List of collections of parameters for each commander to generate
        """

        logger.info(f"Generating {options['batch']} commanders with the following options: \n{pprint.pformat(options)}")

        #If their is unset options, randomize them for each commander
        params = []
        param = {
            "race": Race.get(Race.getTitle().index(options["race"])+1),
        }
        for i in range(options["batch"]):
            #Sex option does not need compatibility check, as all races have both
            if options["sex"] == "":
                param["sex"] = random.choice(Sex.list())
            else:
                param["sex"] = Sex.get(Sex.getTitle().index(options["sex"])+1)

            if options["subtype"] == "":
                param["subtype"] = random.choice(Subtype.getByRace(param["race"].title))
            else:
                param["subtype"] = Subtype.get(Subtype.getTitle().index(options["subtype"])+1)
                #Check parameter compatibility
                assert param["subtype"].race == options['race'], f"Invalid subtype: {options['subtype']} for {options['race']}"

            if options["rank"] == "":
                param["rank"] = random.choice(Rank.getByRace(param["race"].title))
            else:
                param["rank"] = Rank.get(Rank.getTitle().index(options["rank"])+1)
                #Check parameter compatibility
                assert options['race'] in param["rank"].race, f"Invalid rank: {options['rank']} for {options['race']}"

            logger.debug(f"Commander #{i} generated options: \n{pprint.pformat(param)}")
            
            params.append(param.copy())

        return params
