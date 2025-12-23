{-
Mats Vink
Informatica
15874648

Dit programma lost Sudoku puzzels op met behulp van constraint satisfaction.
Het ondersteunt zowel standaard Sudoku's als NRC-Sudoku's die extra constraint-
regio's hebben. De solver gebruikt een backtracking algoritme met constraint
propagation om puzzels efficiënt op te lossen.
-}

import System.Environment
import Data.List
import System.Exit

-- | Basistypes voor Sudoku representatie
type Row = Int
type Column = Int
type Value = Int
type Grid = [[Value]]
type Sudoku = (Row, Column) -> Value
type Constraint = (Row, Column, [Value])
type Node = (Sudoku, [Constraint])

-- | Type voor Sudoku modaliteit
data SudokuMode = Normal | NRC deriving (Eq)

-- | Bereik voor rijen, kolommen en waarden
positions :: [Int]
positions = [1..9]

values :: [Value]
values = [1..9]

-- | Conversie tussen Sudoku en Grid
sud2grid :: Sudoku -> Grid
sud2grid s = [[s (r, c) | c <- positions] | r <- positions]

grid2sud :: Grid -> Sudoku
grid2sud gr = \(r, c) -> pos gr (r, c)
  where pos gr (r, c) = (gr !! (r - 1)) !! (c - 1)

-- | Breidt een Sudoku uit met een nieuwe waarde op een positie
extend :: Sudoku -> (Row, Column, Value) -> Sudoku
extend sud (r, c, v) (i, j) = if r == i && c == j then v else sud (i, j)

-- | Leest een Sudoku uit een bestand
readSudoku :: String -> IO Sudoku
readSudoku filename = do
    stringGrid <- readFile filename
    return $ grid2sud $ map (map readint . words) $ lines stringGrid
  where readint x = read x :: Int

-- | Drukt een Sudoku af op standaard uitvoer
printSudoku :: Sudoku -> IO ()
printSudoku = putStr . unlines . map (unwords . map show) . sud2grid

-- | Krijgt de bestandsnaam van de command line argumenten
getSudokuName :: [String] -> String
getSudokuName [] = error "Filename of sudoku as first argument."
getSudokuName (x:_) = x

-- | Berekent de start positie van een subgrid
getSubgridStart :: Int -> Int
getSubgridStart n = 3 * ((n - 1) `div` 3) + 1

-- | Verzamelt alle waarden in een subgrid
getSubgridValues :: Sudoku -> (Row, Column) -> [Value]
getSubgridValues sud (row, col) =
    let subgridRow = getSubgridStart row
        subgridCol = getSubgridStart col
    in [sud (r, c) | r <- [subgridRow..subgridRow+2],
                     c <- [subgridCol..subgridCol+2],
                     sud (r, c) /= 0]

-- | NRC blokken definieren
nrcBlocks :: [[(Row, Column)]]
nrcBlocks = [
    [(2,2), (2,3), (2,4), (3,2), (3,3), (3,4), (4,2), (4,3), (4,4)],
    [(2,6), (2,7), (2,8), (3,6), (3,7), (3,8), (4,6), (4,7), (4,8)],
    [(6,2), (6,3), (6,4), (7,2), (7,3), (7,4), (8,2), (8,3), (8,4)],
    [(6,6), (6,7), (6,8), (7,6), (7,7), (7,8), (8,6), (8,7), (8,8)]
  ]

-- | Controleert of een positie in een NRC blok zit
isInNrcBlock :: (Row, Column) -> Bool
isInNrcBlock pos = any (pos `elem`) nrcBlocks

-- | Vindt het NRC blok waarin een positie zit, indien aanwezig
getNrcBlock :: (Row, Column) -> Maybe [(Row, Column)]
getNrcBlock pos = find (pos `elem`) nrcBlocks

-- | Controleert of twee posities in hetzelfde NRC blok zitten
sameNrcBlock :: (Row, Column) -> (Row, Column) -> Bool
sameNrcBlock pos1 pos2 =
    case getNrcBlock pos1 of
        Just block -> pos2 `elem` block
        Nothing -> False

-- | Vindt beschikbare waarden in een rij
freeInRow :: Sudoku -> Row -> [Value]
freeInRow sud row = values \\ [sud (row, c) | c <- positions, sud (row, c) /= 0]

-- | Vindt beschikbare waarden in een kolom
freeInColumn :: Sudoku -> Column -> [Value]
freeInColumn sud col = values \\ [sud (r, col) | r <- positions,
                                               sud (r, col) /= 0]

-- | Vindt beschikbare waarden in een subgrid (3x3 blok)
freeInSubgrid :: Sudoku -> (Row, Column) -> [Value]
freeInSubgrid sud pos = values \\ getSubgridValues sud pos

-- | Vindt beschikbare waarden in een NRC blok
freeInNrcBlock :: Sudoku -> (Row, Column) -> [Value]
freeInNrcBlock sud pos =
    if isInNrcBlock pos
    then
        let block = head [b | b <- nrcBlocks, pos `elem` b]
            blockValues = [sud (r, c) | (r, c) <- block, sud (r, c) /= 0]
        in values \\ blockValues
    else values

-- | Vindt alle beschikbare waarden voor een positie
freeAtPos :: Sudoku -> SudokuMode -> (Row, Column) -> [Value]
freeAtPos sud mode (row, col) =
    let standard = freeInRow sud row `intersect`
                  freeInColumn sud col `intersect`
                  freeInSubgrid sud (row, col)
    in if mode == NRC
       then standard `intersect` freeInNrcBlock sud (row, col)
       else standard

-- | Vindt alle open posities in een Sudoku
openPositions :: Sudoku -> [(Row, Column)]
openPositions sud = [(r, c) | r <- positions, c <- positions, sud (r, c) == 0]

-- | Controleert of een rij geldig is (geen duplicaten)
rowValid :: Sudoku -> Row -> Bool
rowValid sud row =
    let rowValues = [sud (row, c) | c <- positions, sud (row, c) /= 0]
    in length rowValues == length (nub rowValues)

-- | Controleert of een kolom geldig is (geen duplicaten)
colValid :: Sudoku -> Column -> Bool
colValid sud col =
    let colValues = [sud (r, col) | r <- positions, sud (r, col) /= 0]
    in length colValues == length (nub colValues)

-- | Controleert of een subgrid geldig is (geen duplicaten)
subgridValid :: Sudoku -> (Row, Column) -> Bool
subgridValid sud pos =
    let subgridValues = getSubgridValues sud pos
    in length subgridValues == length (nub subgridValues)

-- | Controleert of een NRC blok geldig is (geen duplicaten)
nrcBlockValid :: Sudoku -> [(Row, Column)] -> Bool
nrcBlockValid sud block =
    let blockValues = [sud (r, c) | (r, c) <- block, sud (r, c) /= 0]
    in length blockValues == length (nub blockValues)

-- | Controleert of de hele Sudoku consistent is
consistent :: Sudoku -> SudokuMode -> Bool
consistent sud mode =
    all (rowValid sud) positions &&
    all (colValid sud) positions &&
    all (subgridValid sud) [(r, c) | r <- [1,4,7], c <- [1,4,7]] &&
    (mode /= NRC || all (nrcBlockValid sud) nrcBlocks)

-- | Genereert constraints voor alle open posities, gesorteerd op aantal opties
constraints :: Sudoku -> SudokuMode -> [Constraint]
constraints sud mode =
    let openPos = openPositions sud
        constr = [(r, c, freeAtPos sud mode (r, c)) | (r, c) <- openPos]
    in sortBy (\(_, _, vs1) (_, _, vs2) -> compare (length vs1) (length vs2)) constr

-- | Lost een Sudoku op en geeft Maybe Sudoku terug (Nothing als geen oplossing)
solveSudoku :: Sudoku -> SudokuMode -> Maybe Sudoku
solveSudoku sud mode =
    if not (consistent sud mode)
    then Nothing
    else solveNode mode (sud, constraints sud mode)

-- | Lost een node op via backtracking met constraint propagation
solveNode :: SudokuMode -> Node -> Maybe Sudoku
solveNode _ (sud, []) = Just sud
solveNode _ (sud, (r, c, []) : _) = Nothing
solveNode mode (sud, (r, c, v:vs) : cs) =
    let newSud = extend sud (r, c, v)
        newConstraints = updateConstraints mode cs (r, c, v)
    in case solveNode mode (newSud, newConstraints) of
           Just sol -> Just sol
           Nothing -> solveNode mode (sud, (r, c, vs) : cs)

-- | Werkt constraints bij na het toewijzen van een waarde
updateConstraints :: SudokuMode -> [Constraint] -> (Row, Column, Value) -> [Constraint]
updateConstraints mode cs (r, c, v) =
    map (\(r', c', vs') ->
            if affectsPosition mode (r, c) (r', c')
            then (r', c', vs' \\ [v])
            else (r', c', vs')) cs

-- | Controleert of een positie invloed heeft op een andere positie
affectsPosition :: SudokuMode -> (Row, Column) -> (Row, Column) -> Bool
affectsPosition mode (r1, c1) (r2, c2) =
    r1 == r2 ||
    c1 == c2 ||
    sameSubgrid (r1, c1) (r2, c2) ||
    (mode == NRC && sameNrcBlock (r1, c1) (r2, c2))
  where
    sameSubgrid (r1, c1) (r2, c2) =
        let subgridR1 = (r1 - 1) `div` 3
            subgridC1 = (c1 - 1) `div` 3
            subgridR2 = (r2 - 1) `div` 3
            subgridC2 = (c2 - 1) `div` 3
        in subgridR1 == subgridR2 && subgridC1 == subgridC2

-- | Hoofdfunctie
main :: IO ()
main = do
    args <- getArgs
    let filename = getSudokuName args
        -- Bepaal of we in NRC mode zijn door de argumenten te controleren
        mode = if length args > 1 && args !! 1 == "nrc"
               then NRC
               else Normal

    sud <- readSudoku filename
    case solveSudoku sud mode of
        Just solvedSud -> printSudoku solvedSud
        Nothing -> do
            putStrLn "Error: No solution exists for this puzzle."
            exitWith (ExitFailure 1)