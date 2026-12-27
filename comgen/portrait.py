from numpy import random, array, uint8
from PIL import Image
import logging

import comgen.enums
import os

DATABASE_PATH = "data"
UNIFORM_FOLDER = "Uniform"
FACE_FOLDER = "Face"
# Base database has 7 columuns and 5 rows
DATABASE_COLUMNS = 7
DATABASE_ROWS = 5
# Default image padding pixels
BASE_PADDING = 4
# Base commander image size is 177x194 pixels
IMAGE_WIDTH = 177
IMAGE_HEIGHT = 194
# Default head placement for portrait generation
DEFAULT_BACKGROUND_COLOR = (218, 220, 224, 255)
DEFAULT_HEAD_PIXEL_UP = 35
DEFAULT_HEAD_PIXEL_LEFT = 40

logger = logging.getLogger(__name__)

class Portrait:
    def __init__(self, params, seed = None):
        """
        Initializes the Portrait class to generate a commander's portrait
        on a database of images.
        Args:
            params (list): A list of dictionaries containing the commander's attributes (race, sex, subtype, rank)
            seed (int): The seed for the random number generator. Default is None.
        """
        logger.info(f"Generating portraits for {len(params)} commanders")
        self.seed = []                  #List to store the seed for each commanders 
        self.databasePaths = []         #Path for each commanders to the database folders
        self.faceFolders = []           #Folders for each commanders faces
        self.faceFiles = []             #Face files for each commanders
        self.uniformFiles = []          #Uniform files for each commanders
        self.selectedFaceFiles = []     #List to store selected face files for each commanders
        self.selectedUniformFiles = []  #List to store selected uniform files for each commanders
        self.selectedFaceRowCol = []    #List to store selected face row and column for each commanders
        self.selectedUniformRowCol = [] #List to store selected uniform row and column for each commanders
        self.commandersPortrait = []    #List to store the final portraits for each commanders

        for param in params:
            #initialize the seed and store it in the class
            self.seed.append(seed if seed is not None else ord(os.urandom(1)))
            random.seed(self.seed[-1])
            logger.info(f"\tSeed generated: {self.seed[-1]}")
            # Get the database files for the commander's portrait based on the provided parameters
            self.selectDatabaseFiles(param)
            # Select a random face image from the database
            self.faceImage = self.getRandomFace()
            # Select a random uniform image from the database
            self.uniformImage = self.getRandomUniform()
            # Combine the face and uniform images to create the final portrait
            self.commandersPortrait.append(self.combineFaceAndUniform())

    def getPortraits(self):
        """
        Returns the generated portraits for the commanders.
        Returns:
            list: A list of Image objects representing the generated portraits.
        """
        return self.commandersPortrait

    def selectDatabaseFiles(self,param):
        """
        Selects the database files for the commander's portrait based on the provided parameters.
        param: A dictionary containing the commander's attributes (race, sex, subtype, rank)
        """
        # Select the database of images based on the race of the commander
        self.databasePaths.append(f"{DATABASE_PATH}/{param['race'].title.replace(' ', '')}")
        logger.debug(f"\tCommander #{len(self.databasePaths)} Selected database path: {self.databasePaths[-1]}")
        #Select Face folder according to the sex of the commander
        if param['sex'] == comgen.enums.Sex.male:
            self.faceFolders.append(f"{FACE_FOLDER}/Male")
        else:
            self.faceFolders.append(f"{FACE_FOLDER}/Female")
        files = os.listdir(f"{self.databasePaths[-1]}/{self.faceFolders[-1]}")
        self.faceFiles.append([f for f in files if os.path.isfile(f"{self.databasePaths[-1]}/{self.faceFolders[-1]}/{f}")])
        logger.debug(f"\tCommander #{len(self.databasePaths)} Selected face files: {self.faceFiles[-1]}")
        
        #Select Uniform file according to the rank of the commander
        files = os.listdir(f"{self.databasePaths[-1]}/{UNIFORM_FOLDER}")
        self.uniformFiles.append([f for f in files if param['rank'].title.replace(' ', '') in f])
        logger.debug(f"\tCommander #{len(self.databasePaths)} Selected uniform files: {self.uniformFiles[-1]}")

    def getRandomFace(self):
        """
        Selects a random face image from the database.
        Returns:
            Image (Image): The Face image of the selected face database.
        """
        # Select a random face database from the databases
        self.selectedFaceFiles.append(os.path.join(self.databasePaths[-1], self.faceFolders[-1], random.choice(self.faceFiles[-1])))

        # Draw the random face column and row from the selected face database
        row, column = drawRandomRowColumn(self.seed)
        self.selectedFaceRowCol.append((row, column))
        logger.debug(f"\tCommander #{len(self.databasePaths)} Selected face image: {self.selectedFaceFiles[-1]} at row {row} and column {column}")
        im = Image.open(self.selectedFaceFiles[-1])
        # Return the selected face image based on the random row and column
        imFace = getImageFromRowColumn(im, row, column)
        # Recenter the cropped image to remove excess padding and center the content
        faceRecentered = recenterHead(imFace)
        # Extend the head neck
        return extendHead(faceRecentered)

    def getRandomUniform(self):
        """
        Selects a random uniform image from the database.
        Returns:
            Image (Image): The Uniform image of the selected uniform database.
        """
        #Select a random uniform file from the selected uniform databases
        self.selectedUniformFiles.append(os.path.join(self.databasePaths[-1], UNIFORM_FOLDER, random.choice(self.uniformFiles[-1])))

        #Draw the random uniform column and row from the selected uniform database
        row, column = drawRandomRowColumn(self.seed)
        self.selectedUniformRowCol.append((row, column))
        logger.debug(f"\tCommander #{len(self.databasePaths)} Selected uniform image: {self.selectedUniformFiles[-1]} at row {row} and column {column}")
        im = Image.open(self.selectedUniformFiles[-1])
        #Return the selected uniform image based on the random row and column
        uniformImage = getImageFromRowColumn(im, row, column)
        #Center uniform. Because does not work with "recenterImage"
        return recenterTorso(uniformImage)

    def combineFaceAndUniform(self):
        """
        Combines the selected face and uniform images to create the final portrait.
        Args:
            self: The Portrait object containing the selected face and uniform images.
        Returns:
            Image (Image): The combined portrait image.
        """
        #Get max width
        maxWidth = max(self.faceImage.width, self.uniformImage.width)
        #Apply a ratio to the uniform image to match the face image height
        imageRatio = IMAGE_HEIGHT / IMAGE_WIDTH
        maxHeight = int(maxWidth * imageRatio)
        # Create a new commander with a white background to paste the uniform and face images onto
        combinedImage = Image.new("RGBA", (maxWidth, maxHeight), DEFAULT_BACKGROUND_COLOR)
        # Paste the face image onto the combined image
        upper = maxHeight - self.faceImage.height
        left = DEFAULT_HEAD_PIXEL_LEFT
        combinedImage.alpha_composite(self.faceImage, (left, upper))
        # Paste the uniform image onto the combined image
        #Using the alpha_composite method to handle transparency in the uniform image
        upper = maxHeight - self.uniformImage.height
        combinedImage.alpha_composite(self.uniformImage, (0, upper))
        # Resize the combined image to the final portrait size
        resizeImage = combinedImage.resize((IMAGE_WIDTH, IMAGE_HEIGHT), Image.Resampling.LANCZOS)
        logger.info(f"\tCommander #{len(self.databasePaths)} portrait generated.")
        if logger.isEnabledFor(logging.INFO):
            resizeImage.show()
        return resizeImage


def drawRandomRowColumn(seed):
    """
    Draws a random row and column from the selected image database.
    Args:
        seed (int): The seed value for randomization.
    Returns:
        tuple: A tuple containing the random row and column values.
    """
    random.seed(seed)
    row = random.randint(0, DATABASE_ROWS - 1)
    column = random.randint(0, DATABASE_COLUMNS - 1)
    return row, column

def getImageFromRowColumn(im, row, column):
    """
    Retrieves the image from the specified row and column in the image database.
    Args:
        im (Image): The image object representing the image database.
        row (int): The row index of the desired image.
        column (int): The column index of the desired image.
    Returns:
        imRecentered (Image): The image object corresponding to the specified row and column.
    """
    width, height = im.size
    # Report the size of the image database
    logger.debug(f"Image database size: {width}x{height}")
    # Calculate the width and height of each individual image in the database
    imageWidth = width // DATABASE_COLUMNS
    imageHeight = height // DATABASE_ROWS
    # Calculate the coordinates of the desired image based on the row and column
    left = column * imageWidth
    top = row * imageHeight + BASE_PADDING #Do padding to the top to avoid to take upper images of the database
    right = left + imageWidth
    bottom = top + imageHeight

    imCropped = im.crop((left, top, right, bottom))
    if logger.isEnabledFor(logging.DEBUG):
        imCropped.show()
    
    return imCropped

def recenterHead(im):
    """
    Re-centers the head by removing excess padding and centering the content.
    Args:
        im (Image): The image object to be re-centered.
    Returns:
        recenteredIm (Image): The re-centered image object.
    """
    # Convert the image to RGBA mode if it's not already
    if im.mode != 'RGBA':
        im = im.convert('RGBA')
    
    # Get the bounding box of the non-transparent pixels in the image
    bbox = im.getbbox()

    imSize = im.size
    
    # Crop the image to the bounding box
    imCropped = im.crop(bbox)
    
    # Create a new image with a white background
    recenteredIm = Image.new("RGBA", imSize, (0,0,0,0))
    
    # Calculate the position to paste the cropped image onto the new image
    left = (imSize[0] - imCropped.width) // 2
    top = (imSize[1] - imCropped.height)
    
    # Paste the cropped image onto the new image
    recenteredIm.paste(imCropped, (left, top))
    
    if logger.isEnabledFor(logging.DEBUG):
        recenteredIm.show("Image Recentered")
    
    return recenteredIm

def recenterTorso(im):
    """
    Re-centers the torso image by removing excess padding and centering the content.
    Args:
        im (Image): The image object to be re-centered.
    Returns:
        recenteredIm (Image): The re-centered image object.
    """

    #Get color of the bottom line othe torso
    imSize = im.size
    pixelsData = im.convert("RGB").get_flattened_data()
    #Not truly taking the bottom line in case if the torso is not fully at the bottom
    bottomPixels = pixelsData[imSize[0]*imSize[1]-imSize[0]*10:imSize[0]*imSize[1]-imSize[0]*9]
    #Considering the torso symetric, check the number of pixel to move
    leftIdc = 0
    while bottomPixels[leftIdc] == (0,0,0):
        leftIdc += 1
    rightIdc = imSize[0]-1
    while bottomPixels[rightIdc] == (0,0,0):
        rightIdc -= 1
    leftDiff = ((imSize[0]-rightIdc)-leftIdc)//2
    #Loop on the last pixels to see how many bands to remove
    bottomBands = 0
    pixelsData = im.get_flattened_data()
    while pixelsData[imSize[0]*imSize[1]-imSize[0]*bottomBands-imSize[0]//2][3] != 255:
        bottomBands += 1
    # Create a new image with a transparent background
    recenteredIm = Image.new("RGBA", imSize, (0,0,0,0))
    # Paste the cropped image onto the new image
    recenteredIm.paste(im, (leftDiff, bottomBands))

    if logger.isEnabledFor(logging.DEBUG):
        recenteredIm.show("Image Recentered")

    return recenteredIm

def extendHead(im):
    """
    Extend head neck in order to make junction with collar uniforms
    Args:
        im (Image): the head image to extend
    Returns:
        extendedIm (Image): the head image extended
    """
    # Create the extended picture
    imSize = im.size
    extendedIm = Image.new("RGBA", (imSize[0],imSize[1]+DEFAULT_HEAD_PIXEL_UP), (0,0,0,0))
    # Copy the head in the picture
    extendedIm.alpha_composite(im,(0,0))
    # Get the 3rd bottom line of the head
    pixelsData = im.get_flattened_data()
    bottomPixels = pixelsData[imSize[0]*imSize[1]-imSize[0]*6:imSize[0]*imSize[1]-imSize[0]*5]
    # Extend the neck not fully, in order to not overpass the uniform
    neckPixels = array(bottomPixels*(DEFAULT_HEAD_PIXEL_UP-10),dtype=uint8).reshape(DEFAULT_HEAD_PIXEL_UP-10,imSize[0],4)
    neckExtension = Image.fromarray(neckPixels,"RGBA")
    extendedIm.alpha_composite(neckExtension,(0,imSize[1]-6))
    return extendedIm