from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import random
import time

windowWidth, windowHeight = 800, 600
lastFrameTime = time.time()
diamondHorizontalRatio = random.uniform(50/800, 700/800)
diamondVerticalRatio = 550 / 600
diamondFallSpeed = 3
isPaused = False
isGameOver = False
diamondSizeRatio = 20 / 800
catcherHorizontalRatio = 350 / 800
catcherWidthRatio = 100 / 800
playerScore = 0
gameOverHandled = False
diamondColor = (
    random.uniform(0.8, 1.0),
    random.uniform(0.7, 1.0),
    random.uniform(0.9, 1.0)
)

def renderFrame():
    global diamondVerticalRatio, isGameOver, lastFrameTime, gameOverHandled, isPaused

    diamondHitGround = windowSizeManager(diamondVerticalRatio, 'h') < 0

    glClear(GL_COLOR_BUFFER_BIT)
    drawControlButtons()

    deltaTime = time.time() - lastFrameTime
    lastFrameTime = time.time()

    if not isPaused:
        if not isGameOver:
            diamondVerticalRatio -= (diamondFallSpeed * deltaTime * 60) / windowHeight
        if diamondHitGround and not gameOverHandled:
            isGameOver = True
            gameOverHandled = True
            print(f"Game Over! Score: {playerScore}")

    if not isGameOver or isPaused:
        drawDiamond(
            windowSizeManager(diamondHorizontalRatio, "w"),
            windowSizeManager(diamondVerticalRatio, "h"),
            windowSizeManager(diamondSizeRatio, 'w')
        )

    drawCatcher()
    checkCatchCollision()
    glutSwapBuffers()


def cohenAlgorithm(x1, y1, x2, y2):
    dx = abs(x2 - x1)
    dy = abs(y2 - y1)
    isHorizon = dx >= dy
    horizontalMapping = {
        (x2-x1)>=0 and (y2-y1)>=0: 0,
        (x2-x1)>=0 and (y2-y1)<0: 7,
        (x2-x1)<0 and (y2-y1)>=0: 3,
        (x2-x1)<0 and (y2-y1)<0: 4
    }
    verticalMapping = {
        (x2-x1)>=0 and (y2-y1)>=0: 1,
        (x2-x1)>=0 and (y2-y1)<0: 6,
        (x2-x1)<0 and (y2-y1)>=0: 2,
        (x2-x1)<0 and (y2-y1)<0: 5
    }
    if not (isHorizon):
        return verticalMapping[True]
    else:
        return horizontalMapping[True]

def windowSizeManager(ratio,triggered):
    if triggered=="w":
        return int(windowWidth * ratio)
    elif triggered=="h":
        return int(windowHeight * ratio)

def drawPixel(x, y):
    glBegin(GL_POINTS)
    glVertex2i(x, y)
    glEnd()

def drawLine(x1, y1, x2, y2):
    octant = cohenAlgorithm(x1, y1, x2, y2)
    startX, startY = convertPointToOctantZero(x1, y1, octant)
    endX, endY   = convertPointToOctantZero(x2, y2, octant)
    dx = endX - startX
    dy = endY - startY
    decisionParam = 2 * dy - dx
    incrementEast = 2 * dy
    incrementNorthEast = 2 * dy - 2 * dx
    currentX, currentY = startX, startY
    while currentX <= endX:
        pixelX, pixelY = convertPointFromOctantZero(currentX, currentY, octant)
        drawPixel(int(pixelX), int(pixelY))
        if decisionParam > 0:
            currentY += 1
            decisionParam += incrementNorthEast
        else:
            decisionParam += incrementEast
        currentX += 1

def drawDiamond(centerX, centerY, halfSize):
    glColor3f(*diamondColor)
    drawLine(centerX, centerY, centerX + halfSize, centerY + halfSize)
    drawLine(centerX, centerY, centerX - halfSize, centerY + halfSize)
    drawLine(centerX - halfSize, centerY + halfSize, centerX, centerY + 2 * halfSize)
    drawLine(centerX + halfSize, centerY + halfSize, centerX, centerY + 2 * halfSize)

def drawCatcher():
    catcherHeight = 20
    catcherX = windowSizeManager(catcherHorizontalRatio,"w")
    catcherY = 0
    catcherWidth = windowSizeManager(catcherWidthRatio, "w")
    glColor3f(1, 0, 0) if isGameOver else glColor3f(1, 1, 1)
    drawLine(catcherX + int(catcherWidth * 0.1), catcherY,
             catcherX + catcherWidth - int(catcherWidth * 0.1), catcherY)
    drawLine(catcherX, catcherY + catcherHeight,
             catcherX + int(catcherWidth * 0.1), catcherY)
    drawLine(catcherX + catcherWidth - int(catcherWidth * 0.1), catcherY,
             catcherX + catcherWidth, catcherY + catcherHeight)
    drawLine(catcherX, catcherY + catcherHeight,
             catcherX + catcherWidth, catcherY + catcherHeight)
    
def convertPointToOctantZero(x, y, octant):
    octantToZeroMap = {
        0: (x, y),  1: (y, x),  2: (y, -x), 3: (-x,  y),
        4: (-x, -y), 5: (-y, -x), 6: (-y,  x), 7: (x, -y)
    }
    return octantToZeroMap[octant]

def convertPointFromOctantZero(x, y, octant):
    octantFromZeroMap = {
        0: (x,  y), 1: (y,  x), 2: (-y,  x), 3: (-x,  y),
        4: (-x, -y), 5: (-y, -x), 6: ( y, -x), 7: ( x, -y)
    }
    return octantFromZeroMap[octant]

def drawControlButtons():
    # Restart button (left arrow)
    glColor3f(0, 1, 1)
    drawLine(windowSizeManager(50/800, "w"), windowSizeManager(570/600, "h"),
             windowSizeManager(30/800, "w"), windowSizeManager(580/600, "h"))
    drawLine(windowSizeManager(30/800, "w"), windowSizeManager(580/600, "h"),
             windowSizeManager(50/800, "w"), windowSizeManager(590/600, "h"))
    drawLine(windowSizeManager(30/800, "w"), windowSizeManager(580/600, "h"),
             windowSizeManager(70/800, "w"), windowSizeManager(580/600, "h"))

    # Pause / Play toggle button (center)
    glColor3f(1, 0.75, 0)
    if not isPaused:
        drawLine(windowSizeManager(390/800, "w"), windowSizeManager(570/600, "h"),
                 windowSizeManager(390/800, "w"), windowSizeManager(590/600, "h"))
        drawLine(windowSizeManager(410/800, "w"), windowSizeManager(570/600, "h"),
                 windowSizeManager(410/800, "w"), windowSizeManager(590/600, "h"))
    else:
        drawLine(windowSizeManager(390/800, "w"), windowSizeManager(570/600, "h"),
                 windowSizeManager(410/800, "w"), windowSizeManager(580/600, "h"))
        drawLine(windowSizeManager(410/800, "w"), windowSizeManager(580/600, "h"),
                 windowSizeManager(390/800, "w"), windowSizeManager(590/600, 'h'))
        drawLine(windowSizeManager(390/800, "w"), windowSizeManager(590/600, "h"),
                 windowSizeManager(390/800, "w"), windowSizeManager(570/600, "h"))

    # Exit button (X cross)
    glColor3f(1, 0, 0)
    drawLine(windowSizeManager(740/800, "w"), windowSizeManager(570/600, "h"),
             windowSizeManager(760/800, 'w'), windowSizeManager(590/600, "h"))
    drawLine(windowSizeManager(760/800, "w"), windowSizeManager(570/600, "h"),
             windowSizeManager(740/800, 'w'), windowSizeManager(590/600, "h"))

def checkCatchCollision():
    global isGameOver, playerScore, diamondVerticalRatio
    global diamondHorizontalRatio, diamondFallSpeed, diamondColor, diamondSizeRatio

    catcherY = 0
    catcherX = windowSizeManager(catcherHorizontalRatio, "w")
    catcherWidth = windowSizeManager(catcherWidthRatio, "w")
    catcherBoundingBox = (catcherX, catcherY, catcherWidth, 20)

    diamondX = windowSizeManager(diamondHorizontalRatio, 'w')
    diamondY = windowSizeManager(diamondVerticalRatio, 'h')
    diamondPixelSize = windowSizeManager(diamondSizeRatio, "w")
    diamondBoundingBox = (diamondX - diamondPixelSize, diamondY, 2 * diamondPixelSize, 2 * diamondPixelSize)

    caughtHorizontally = (catcherBoundingBox[0] < diamondBoundingBox[0] + diamondBoundingBox[2] and
                          catcherBoundingBox[0] + catcherBoundingBox[2] > diamondBoundingBox[0])
    caughtVertically   = (catcherBoundingBox[1] < diamondBoundingBox[1] + diamondBoundingBox[3] and
                          catcherBoundingBox[1] + catcherBoundingBox[3] > diamondBoundingBox[1])

    if caughtHorizontally and caughtVertically:
        diamondVerticalRatio = 550 / 600
        diamondHorizontalRatio = random.uniform(50 / 800, 700 / 800)
        diamondFallSpeed += 0.40
        playerScore += 1
        diamondColor = (random.random(), random.random(), random.random())
        print("Score:", playerScore)


def handleWindowResize(newWidth, newHeight):
    global windowWidth, windowHeight, lastFrameTime
    if newHeight == 0:
        newHeight = 1
    windowWidth = newWidth
    windowHeight = newHeight
    glViewport(0, 0, windowWidth, windowHeight)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluOrtho2D(0, windowWidth, 0, windowHeight)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()
    lastFrameTime = time.time()

def handleArrowKeyInput(key, x, y):
    global catcherHorizontalRatio
    catcherWidth = windowSizeManager(catcherWidthRatio, "w")
    currentCatcherX = windowSizeManager(catcherHorizontalRatio, 'w')
    if isGameOver or isPaused:
        return
    if key == GLUT_KEY_LEFT and currentCatcherX > 0:
        catcherHorizontalRatio = max(0, (currentCatcherX - 10) / windowWidth)
    elif key == GLUT_KEY_RIGHT and currentCatcherX + catcherWidth < windowWidth:
        catcherHorizontalRatio = min((windowWidth - catcherWidth) / windowWidth,
                                     (currentCatcherX + 10) / windowWidth)

def handleMouseClick(button, state, x, y):
    global isPaused, isGameOver, catcherHorizontalRatio, diamondVerticalRatio
    global diamondHorizontalRatio, playerScore, diamondFallSpeed
    global diamondColor, lastFrameTime, gameOverHandled

    if state == GLUT_DOWN:
        openGLx = x
        openGLy = windowHeight - y

        clickedRestartButton = (windowSizeManager(30/800, "w") <= openGLx <= windowSizeManager(70/800, "w") and
                                windowSizeManager(570/600, "h") <= openGLy <= windowSizeManager(590/600, "h"))
        clickedPausePlayButton = (windowSizeManager(390/800, "w") <= openGLx <= windowSizeManager(410/800, "w") and
                                  windowSizeManager(570/600, "h") <= openGLy <= windowSizeManager(590/600, "h"))
        clickedExitButton = (windowSizeManager(740/800, "w") <= openGLx <= windowSizeManager(760/800, "w") and
                             windowSizeManager(570/600, "h") <= openGLy <= windowSizeManager(590/600, "h"))

        if clickedRestartButton:
            isPaused = False
            isGameOver = False
            gameOverHandled = False
            playerScore = 0
            diamondVerticalRatio = 550 / 600
            diamondHorizontalRatio = random.uniform(50 / 800, 700 / 800)
            diamondFallSpeed = 3
            diamondColor = (random.random(), random.random(), random.random())
            lastFrameTime = time.time()
            print("Starting over!")
        elif clickedPausePlayButton:
            isPaused = not isPaused
        elif clickedExitButton:
            print("Goodbye! Score:", playerScore)
            glutLeaveMainLoop()

def scheduleNextFrame(callbackValue):
    glutPostRedisplay()
    glutTimerFunc(16, scheduleNextFrame, 0)

def initializeOpenGLSettings():
    glClearColor(0, 0, 0, 1)
    gluOrtho2D(0, windowWidth, 0, windowHeight)

def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB)
    glutInitWindowSize(windowWidth, windowHeight)
    glutCreateWindow(b"Catch the Diamonds!")
    initializeOpenGLSettings()
    glutDisplayFunc(renderFrame)
    glutSpecialFunc(handleArrowKeyInput)
    glutMouseFunc(handleMouseClick)
    glutReshapeFunc(handleWindowResize)
    glutTimerFunc(0, scheduleNextFrame, 0)
    glutMainLoop()

main()