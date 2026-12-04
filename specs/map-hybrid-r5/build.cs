#:project ../../../pgm-studio/src/PgmStudio.Export/PgmStudio.Export.csproj
#:property TreatWarningsAsErrors=true
#:property PublishAot=false

// The studio's build of a hybrid board over a stepwise ground handed over as files.
//   dotnet run build.cs [board]
// The board defaults to map-hybrid-r5. Reads the hand-over in freeform/lib/studies/dtm-plot/handover/<board>/ and
// the finish in specs/<board>/finish.json; writes maps/mixed/<board>/ (world + map.xml + findings.txt),
// maps/mixed/<board>-stages/ (every step and every build stage in a row) and the pictures under specs/<board>/.

using System.Text;
using System.Text.Json;
using PgmStudio.Analysis.Playability;
using PgmStudio.Domain;
using PgmStudio.Export;
using PgmStudio.Geom;
using PgmStudio.Minecraft.Anvil;
using PgmStudio.Minecraft.Dressing;
using PgmStudio.Minecraft.Houses;
using PgmStudio.Minecraft.Library;
using PgmStudio.Minecraft.Painting;
using PgmStudio.Minecraft.Render;
using PgmStudio.Pgm;
using PgmStudio.Pgm.Authoring;
using PgmStudio.Pgm.Sketch;
using PgmStudio.Vocabulary;

var here = (string)AppContext.GetData("EntryPointFileDirectoryPath")!;
var repository = Path.GetFullPath(Path.Combine(here, "..", ".."));
var handovers = Path.Combine(repository, "freeform", "lib", "studies", "dtm-plot", "handover");
var Name = args.Length > 0 ? args[0] : "map-hybrid-r5";
var handover = Path.GetFullPath(Path.Combine(handovers, Name));
var boardSpec = Path.Combine(repository, "specs", Name);
using var finishDoc = JsonDocument.Parse(File.ReadAllBytes(Path.Combine(boardSpec, "finish.json")));
var finish = finishDoc.RootElement;
var renders = Path.Combine(boardSpec, finish.GetProperty("renders").GetString()!);
var mapDir = Path.Combine(repository, "maps", "mixed", Name);
var stagesDir = Path.Combine(repository, "maps", "mixed", $"{Name}-stages");

Console.WriteLine($"hand-over: {handover}");
var steps = StepwiseGround.Read(handover);
using var placesDoc = JsonDocument.Parse(File.ReadAllBytes(Path.Combine(handover, "places.json")));
using var objectivesDoc = JsonDocument.Parse(File.ReadAllBytes(Path.Combine(handover, "objectives.json")));
var objectives = objectivesDoc.RootElement;
var mode = steps.Board.Symmetry;
var (centreX, centreZ) = (steps.Board.CentreX, steps.Board.CentreZ);
var images = Math.Max(1, Symmetry.Order(mode));
string[] teamIds = ["red", "blue"];
string[][] woolColours = [["orange", "pink", "magenta"], ["light_blue", "cyan", "lime"]];

// ── The spaces the ground left hollow, one layer each, for every image of the board ──────────────────────
var spaces = new List<GroundSpace>();
foreach (var place in placesDoc.RootElement.GetProperty("places").EnumerateArray())
{
    var kind = place.TryGetProperty("kind", out var stated) ? stated.GetString() : null;
    if (kind is not ("room" or "hall" or "lane" or "stair") || !place.TryGetProperty("floor", out var floorAt)) continue;
    var floor = floorAt.GetInt32();
    var corners = place.GetProperty("points").EnumerateArray().Select(point => (X: point[0].GetDouble(), Z: point[1].GetDouble())).ToList();
    var (minX, minZ) = ((int)Math.Floor(corners.Min(c => c.X)), (int)Math.Floor(corners.Min(c => c.Z)));
    var (maxX, maxZ) = ((int)Math.Floor(corners.Max(c => c.X)), (int)Math.Floor(corners.Max(c => c.Z)));
    for (var image = 0; image < images; image++)
    {
        var (ax, az) = Cell(minX, minZ, image);
        var (bx, bz) = Cell(maxX, maxZ, image);
        spaces.Add(new GroundSpace(SpaceLayer(place.GetProperty("id").GetString()!, image),
            new BlockBox(Math.Min(ax, bx), floor - 1, Math.Min(az, bz), Math.Max(ax, bx), floor + 1, Math.Max(az, bz))));
    }
}

spaces.Sort((first, second) =>
    (first.Box.Width * first.Box.Depth).CompareTo(second.Box.Width * second.Box.Depth));

// ── The intent: both teams' pieces, the second fanned by the board's symmetry ──────────────────────────────
var spawn = objectives.GetProperty("spawn");
var spawnAt = Xyz(spawn.GetProperty("at"));
var faces = spawn.GetProperty("faces");
var spawns = new List<SpawnIntent>();
var destroyables = new List<DestroyableIntent>();
var wools = new List<WoolIntent>();
var areas = new List<PieceArea>();
for (var image = 0; image < Math.Min(images, teamIds.Length); image++)
{
    var team = teamIds[image];
    var (sx, sz) = Fan(spawnAt.X + 0.5, spawnAt.Z + 0.5, image);
    var (fx, fz) = Fan(faces[0].GetDouble() + 0.5, faces[1].GetDouble() + 0.5, image);
    spawns.Add(new SpawnIntent
    {
        Id = $"spawn-{team}", Team = team, Point = new Pt(sx, spawnAt.Y + 1, sz),
        Yaw = Math.Atan2(-(fx - sx), fz - sz) * 180 / Math.PI, Reflected = Symmetry.Reflects(mode, image),
        Stamp = new StampId("spawn", "spawn", image),
    });

    var monumentIndex = 0;
    var monumentStyle = new DestroyableIntent().Style;
    DestroyableStyles.TryParse(monumentStyle, out var parsedStyle);
    var (monumentWidth, _, monumentDepth) = ObjectiveFootprint.Destroyable(parsedStyle);
    foreach (var monument in Each("monuments"))
    {
        var at = Xyz(monument.GetProperty("at"));
        var (mx, mz) = ObjectiveFootprint.ImageAnchor(at.X, at.Z, mode, centreX, centreZ, image, monumentWidth, monumentDepth);
        destroyables.Add(new DestroyableIntent
        {
            Id = $"monument-{(char)('a' + monumentIndex)}-{team}", Owner = team,
            Name = $"Monument {(char)('A' + monumentIndex)}", Anchor = new Pt(mx, at.Y + 1, mz),
            Stamp = new StampId("destroyable", $"monument-{monumentIndex}", image),
        });
        monumentIndex++;
    }

    var woolIndex = 0;
    foreach (var wool in Each("wools"))
    {
        var at = Xyz(wool.GetProperty("at"));
        var box = wool.GetProperty("room_box");
        var (low, high) = (Xyz(box[0]), Xyz(box[1]));
        var (ax, az) = Cell(low.X, low.Z, image);
        var (bx, bz) = Cell(high.X, high.Z, image);
        var (wx, wz) = Fan(at.X + 0.5, at.Z + 0.5, image);
        var region = new Rect(Math.Min(ax, bx), Math.Min(az, bz), Math.Max(ax, bx) + 1, Math.Max(az, bz) + 1);
        var doors = wool.GetProperty("doors").EnumerateArray().Select(door =>
        {
            var doorAt = Xyz(door.GetProperty("at"));
            var outward = door.GetProperty("faces");
            var edge = RoomEdges.Nearest((outward[0].GetInt32(), outward[1].GetInt32()), RoomEdges.All)!.Value;
            var drawn = new Rect(low.X, low.Z, high.X + 1, high.Z + 1);
            var (onX, onZ) = edge switch
            {
                RoomEdge.NegZ => (doorAt.X + 0.5, drawn.MinZ),
                RoomEdge.PosZ => (doorAt.X + 0.5, drawn.MaxZ),
                RoomEdge.NegX => (drawn.MinX, doorAt.Z + 0.5),
                _ => (drawn.MaxX, doorAt.Z + 0.5),
            };
            return StatedDoor.At(edge, onX, onZ).Fanned(mode, centreX, centreZ, image);
        }).ToList();
        wools.Add(new WoolIntent
        {
            Id = $"wool-{woolIndex}-{team}", Owner = team, Color = woolColours[image][woolIndex % 3], Spawn = new Pt(wx, at.Y, wz), Protection = [region],
            Layer = SpaceLayer(wool.GetProperty("room").GetString()!, image), Doors = doors,
            Reflected = Symmetry.Reflects(mode, image), Stamp = new StampId("wool", $"wool-{woolIndex}", image),
        });
        woolIndex++;
    }

    foreach (var zone in Each("build_zones"))
    {
        var rect = FannedRect(zone.GetProperty("box"), image);
        areas.Add(new PieceArea(rect.MinX, rect.MinZ, rect.MaxX, rect.MaxZ));
    }
}

var top = steps.Origin.Y + steps.Size.Y;
var intent = new MapIntent
{
    Teams = [new TeamDef { Id = "red", Name = "Red", Color = "red" }, new TeamDef { Id = "blue", Name = "Blue", Color = "blue" }],
    MaxPlayers = 24,
    Spawns = spawns,
    Destroyables = destroyables.Count > 0 ? destroyables : null,
    Wools = wools.Count > 0 ? wools : null,
    Build = new BuildIntent { Areas = areas },
    Observer = new ObserverIntent { Point = new Pt(Math.Floor(centreX), Math.Min(top + 8, 200), Math.Floor(centreZ)) },
    Symmetry = mode is null ? null : new SymmetryIntent { Mode = mode, CenterX = centreX, CenterZ = centreZ },
    Meta = new MetaIntent { Name = Name },
};

// ── The finish: the land painted by its angle, the section's lining and the walls outside it one wall material
// with one team-clay band round the hall, the floors of the lane and the flights one plain material ───────────
var stone = new SolidMaterial(1, 0);
var wallBlock = new SolidMaterial(98, 0);
var floorBlock = new SolidMaterial(1, 6);
var bandY = finish.GetProperty("bandY").GetInt32();
var snowLine = finish.GetProperty("snowLine").GetInt32();
var slope = TerrainThemeJson.DeserializeMaterial(
    """{"kind":"layered","axis":"slope","stack":{"ending":"hold","bands":[{"material":{"kind":"solid","id":2,"data":0},"thickness":35},{"material":{"kind":"solid","id":3,"data":1},"thickness":15},{"material":{"kind":"solid","id":1,"data":0},"thickness":45}]}}""");
var snow = new SnowFall { Above = snowLine };
var land = new CellPaint(new TerrainTheme { Surface = new TopBand(slope, Depth: 1), Rim = new TopBand(slope, Depth: 1), Snow = snow });
var roofTop = objectives.GetProperty("bedrock_box").GetProperty("roof").GetInt32() + objectives.GetProperty("bedrock_box").GetProperty("cover").GetInt32();
var lining = new LayeredMaterial(new BandStack(
[
    new Band(wallBlock, bandY),
    new Band(new TeamTintedMaterial(159, wallBlock)),
    new Band(wallBlock, roofTop - bandY),
    new Band(stone),
]), BandAxis.Height);
var structure = new CellPaint(new TerrainTheme
{
    Surface = new TopBand(slope, Depth: 1), Rim = new TopBand(slope, Depth: 1), Wall = lining, Fill = lining, Snow = snow,
});
var walls = new CellPaint(TerrainTheme.OfMaterial(wallBlock, TerrainTheme.Default));
var floors = new CellPaint(new TerrainTheme { Surface = new TopBand(floorBlock, Depth: 1), Rim = new TopBand(floorBlock, Depth: 1) });

var outline = objectives.GetProperty("bedrock_box").GetProperty("outline").EnumerateArray()
    .Select(corner => (X: corner[0].GetDouble(), Z: corner[1].GetDouble())).ToList();
var places = placesDoc.RootElement.GetProperty("places").EnumerateArray().ToList();
var stairBoxes = places.Where(place => KindOf(place) == "stair").Select(place => BoxOf(place)).ToList();

// The walls outside the hall are the columns the cheek-wall step lays in its own colour.
var cheekStep = steps.GroundSteps.First(step => step.Name.StartsWith("10g", StringComparison.Ordinal));
var cheekColour = (Id: 35, Data: 14);
var cheeks = new HashSet<(int X, int Z)>();
foreach (var (x, z) in steps.Cells())
{
    if (z < 0) continue;
    for (var y = steps.Origin.Y; y < top; y++)
        if (steps.BlockAt(cheekStep, x, y, z) == cheekColour) { cheeks.Add((x, z)); break; }
}

CellPaint ThemeAt(string layer, int x, int z)
{
    var (rx, rz) = Red(x, z);
    if (stairBoxes.Any(box => box.Holds(rx, rz))) return floors;
    if (layer != SketchLayer.GroundId) return floors;
    if (cheeks.Contains((rx, rz))) return walls;
    return Inside(outline, rx + 0.5, rz + 0.5) ? structure : land;
}

// The main road is laid by the path method and claims its ground; every other path is paint on the ground.
var props = new List<PlacedProp>();
uint seed = 1;
foreach (var place in places)
{
    var kind = KindOf(place);
    if (kind is not ("road" or "path")) continue;
    props.Add(new StrokeProp
    {
        Id = place.GetProperty("id").GetString()!, Seed = seed++, Radius = kind == "road" ? 1.5 : 1.0, ClaimsGround = kind == "road",
        Pave = kind == "road" ? new SolidMaterial(13, 0) : new SolidMaterial(3, 1),
        Points = [.. place.GetProperty("points").EnumerateArray().Select(point => new[] { point[0].GetDouble() + 0.5, point[1].GetDouble() + 0.5 })],
    });
}

// The houses the finish places beside the spawn, each on its two corners.
(string Style, int MinX, int MinZ, int MaxX, int MaxZ)[] houses = [.. finish.GetProperty("houses").EnumerateArray().Select(house =>
{
    var corners = house.GetProperty("corners");
    return (house.GetProperty("style").GetString()!, corners[0][0].GetInt32(), corners[0][1].GetInt32(), corners[1][0].GetInt32(), corners[1][1].GetInt32());
})];
foreach (var (style, minX, minZ, maxX, maxZ) in houses)
    props.Add(new HouseProp
    {
        Id = $"house-{seed}", Seed = seed++, StyleKey = style, Style = SeedFolder.House(style),
        Wings = [new AuthoredWing([[minX, minZ], [maxX, maxZ]])],
    });

// Trees and boulders over the land: a jittered lattice on the drawn half, off the flat places, the flights, the
// roads and paths, the houses and the walls, and off ground steeper than a climbable hill.
var laidTop = new Dictionary<(int X, int Z), int>();
foreach (var (x, z) in steps.Cells())
{
    if (z < 0) continue;
    for (var y = top - 1; y >= steps.Origin.Y; y--)
        if (steps.BlockAt(steps.Laid, x, y, z).Id is var id && id != 0) { if (id == 1) laidTop[(x, z)] = y; break; }
}
string[] treeStyles = ["tiny-oak-1", "large-pine-1", "dark-oak-1", "tall-spruce-1", "small-olive-1", "tiny-spruce-1", "acacia-1", "tiny-oak-4"];
var cutTrees = SeedFolder.Trees.Trees.ToDictionary(tree => tree.Name, tree => tree.Style);
(string Name, BoulderStyle Style)[] boulderStyles =
[
    ("arceon", SeedFolder.Boulders.Single(entry => entry.Name == "erratic").Style with { Form = BoulderForm.Arceon }),
    ("erratic", SeedFolder.Boulders.Single(entry => entry.Name == "erratic").Style),
    ("arceon-large", SeedFolder.Boulders.Single(entry => entry.Name == "erratic").Style with { Form = BoulderForm.Arceon, Size = 6 }),
    ("outcrop", SeedFolder.Boulders.Single(entry => entry.Name == "outcrop").Style),
];
bool KeptOff(int x, int z)
{
    foreach (var place in places)
    {
        var kind = KindOf(place);
        if (place.GetProperty("shape").GetString() == "ring" && kind == "flat"
            && Near(x, z, 2, (px, pz) => Inside(RingOf(place), px, pz))) return true;
        if (place.GetProperty("shape").GetString() == "box" && BoxOf(place).Grown(2).Holds(x, z)) return true;
        if (kind is "road" or "path" && LineOf(place).Zip(LineOf(place).Skip(1)).Any(leg => Distance(x + 0.5, z + 0.5, leg.First, leg.Second) < 4)) return true;
    }
    if (houses.Any(house => x >= house.MinX - 3 && x <= house.MaxX + 3 && z >= house.MinZ - 3 && z <= house.MaxZ + 3)) return true;
    if (cheeks.Any(cell => Math.Abs(cell.X - x) <= 2 && Math.Abs(cell.Z - z) <= 2)) return true;
    if (!laidTop.TryGetValue((x, z), out var height)) return true;
    for (var dx = -2; dx <= 2; dx++)
        for (var dz = -2; dz <= 2; dz++)
            if (!laidTop.TryGetValue((x + dx, z + dz), out var near) || Math.Abs(near - height) > 3) return true;
    return false;
}
// A boulder bedded into the land over the roof can reach through its cover into the roof's bedrock; a finish that
// says so keeps boulders three blocks off the roof's outline.
var bouldersOffRoof = finish.TryGetProperty("bouldersOffRoof", out var offRoof) && offRoof.GetBoolean();
const int Lattice = 6;
var standing = 0;
for (var cx = steps.Origin.X + 2; cx < steps.Origin.X + steps.Size.X - 2; cx += Lattice)
    for (var cz = 12; cz < steps.Origin.Z + steps.Size.Z - 2; cz += Lattice)
    {
        var hash = (uint)((cx * 73856093) ^ (cz * 19349663));
        var (x, z) = (cx + (int)(hash % 5) - 2, cz + (int)(hash / 5 % 5) - 2);
        if (KeptOff(x, z)) continue;
        if (standing++ % 3 == 2)
        {
            if (bouldersOffRoof && Near(x, z, 3, (px, pz) => Inside(outline, px, pz))) continue;
            var (name, style) = boulderStyles[standing / 3 % boulderStyles.Length];
            props.Add(new BoulderProp { Id = $"boulder-{seed}", Seed = seed++, X = x, Z = z, StyleKey = name, Style = style });
        }
        else
        {
            var name = treeStyles[standing % treeStyles.Length];
            props.Add(new TreeProp { Id = $"tree-{seed}", Seed = seed++, X = x, Z = z, StyleKey = name, Style = cutTrees[name] });
        }
    }

// The wool room keeps its bedrock box; inside it a plain shell in the wall material, five courses and a flat lid
// under the box's roof. The spawn stands in a house of the library's.
var woolShell = new HouseStyle
{
    Wall = RoomPart.Of(wallBlock, 5),
    Foundation = new Foundation { Plate = RoomPart.Of(floorBlock), Footing = null },
    Roof = new RoofStyle { Form = RoofForm.Flat, Overhang = 0, Body = wallBlock, Verge = wallBlock },
    Post = null,
    Doorway = new Doorway { Door = DoorMaterial.Air, Height = 4 },
};
var spawnHouse = finish.GetProperty("spawnHouse").GetString()!;
var options = new BuildOptions(
    new RoomShells(woolShell, SeedFolder.House(spawnHouse)), new DressingSymmetry(mode, centreX, centreZ),
    ThemeAt, [], props, [], null, null);
var statedProps = (Trees: props.Count(prop => prop is TreeProp), Boulders: props.Count(prop => prop is BoulderProp), Houses: houses.Length);

// ── The finished map ───────────────────────────────────────────────────────────────────────────────────────
var built = WorldBuilder.BuildOn(BuildGround.OfSteps(steps, spaces), intent, options);
var doc = new Dictionary<string, object?>
{
    ["name"] = Name, ["version"] = "1.0.0",
    ["objective"] = "Destroy the enemy's monuments and capture the wool from under their side of the board.",
};
var composed = MapExportComposer.ComposeBuilt(doc, built, intent);
var report = new StringBuilder();
report.AppendLine($"{Name}, built over the stepwise ground '{steps.Board.Name}' from {handover}");
Directory.CreateDirectory(mapDir);
foreach (var stale in Directory.GetFiles(mapDir, "*.mca", SearchOption.AllDirectories)) File.Delete(stale);
var exit = 0;
if (composed.Refusal is { } refusal)
{
    exit = 1;
    report.AppendLine($"THE EXPORT REFUSED, so no map.xml was written: {refusal.Error} ({refusal.Status}), {refusal.Message}");
    foreach (var finding in refusal.Findings)
        report.AppendLine($"  {finding.Rule} {finding.Message} [{string.Join(", ", finding.Subjects ?? [])}]");
    if (File.Exists(Path.Combine(mapDir, "map.xml"))) File.Delete(Path.Combine(mapDir, "map.xml"));
    WorldFolder.WriteWorld(mapDir, Name, built.World, (built.SpawnX, built.SpawnY, built.SpawnZ), DateTimeOffset.UtcNow.ToUnixTimeMilliseconds());
}
else
    WorldFolder.Write(mapDir, Name, composed.Xml!, built, null, DateTimeOffset.UtcNow.ToUnixTimeMilliseconds());

var composedDoc = composed.Doc ?? doc;
var walk = MapWalk.Built(built, composedDoc);
Section("Station World", Checks.Run(CheckStation.World, built));
Section("Station Xml", Checks.Run(CheckStation.Xml, new ComposedMap(composedDoc, built.ResolvedIntent, Authored: true)));
Section("Station Walk", Checks.Run(CheckStation.Walk, walk));
Section("Station Document", Checks.Run(CheckStation.Document, new MapDocuments(intent, null)));
Section("What the build could not raise as authored", new Findings(built.Declines));
Section("Everything the export carried on the composition", new Findings(composed.Remarks ?? []));
report.AppendLine();
report.AppendLine($"Props stated on the drawn half: {statedProps.Trees} trees, {statedProps.Boulders} boulders, {statedProps.Houses} houses; standing over both halves: "
    + $"{built.Dressing.Trees} trees, {built.Dressing.Boulders} boulders, {built.Dressing.Houses} houses; spawn house '{spawnHouse}', wool room shell in stone bricks");
foreach (var prop in props.Where(prop => prop is TreeProp or BoulderProp or HouseProp))
    report.AppendLine(prop switch
    {
        TreeProp tree => $"  {tree.Id} tree '{tree.StyleKey}' at ({tree.X}, {tree.Z})",
        BoulderProp boulder => $"  {boulder.Id} boulder '{boulder.StyleKey}' ({boulder.Style.Form}, size {boulder.Style.Size}) at ({boulder.X}, {boulder.Z})",
        HouseProp house => $"  {house.Id} house '{house.StyleKey}' on x {house.Wings[0].Corners[0][0]}..{house.Wings[0].Corners[1][0]}, z {house.Wings[0].Corners[0][1]}..{house.Wings[0].Corners[1][1]}",
        _ => "",
    });
report.AppendLine($"Walls outside the hall: {cheeks.Count} columns of the drawn half, from the step '{cheekStep.Name}'");

// ── The walk the Walk station makes: every spawn and objective, the ground it landed on, and whether it is
// the ground its team's spawn stands on; then the bridge each team's kit pays for to each wool ──────────────
var traversal = Traversability.Check(composedDoc, walk.Ground);
report.AppendLine();
report.AppendLine($"The walk (EX1): {traversal.Message}; {traversal.ComponentCount} grounds");
var spawnGround = traversal.Points.Where(landing => landing.Point.Kind == "spawn")
    .ToDictionary(landing => landing.Point.Owner, landing => landing.Component);
foreach (var landing in traversal.Points)
{
    var point = landing.Point;
    var reached = point.Kind == "spawn" ? "" : string.Join(", ", spawnGround.Select(spawnOf =>
        $"from {spawnOf.Key}'s spawn {(spawnOf.Value == landing.Component ? "reached" : "NOT reached")}"));
    report.AppendLine($"  {point.Kind} '{point.Name}' of {point.Owner} at ({point.X}, {point.Y?.ToString() ?? "-"}, {point.Z}): ground {landing.Component}{(reached.Length > 0 ? "; " + reached : "")}");
}
foreach (var isolated in traversal.Isolated)
    report.AppendLine($"  cut off: {isolated.Kind} '{isolated.Name}'{(isolated.For is { } team ? $" for {team}" : "")}");
var kits = KitReach.Check(composedDoc, walk.Ground);
foreach (var team in kits.Teams)
    foreach (var wool in team.Wools)
        report.AppendLine($"  kit of {team.Team} ({team.Kit}, {team.Budget} blocks): wool {wool.Color} of {wool.Owner} at ({wool.X}, {wool.Z}) {wool.Reading}");
report.AppendLine();
report.AppendLine("Where the pieces stand (resolved):");
foreach (var placed in built.ResolvedIntent.Spawns)
    report.AppendLine($"  spawn {placed.Team} at ({placed.Point.X}, {placed.Point.Y}, {placed.Point.Z}) yaw {placed.Yaw:0}");
foreach (var placed in built.ResolvedIntent.Destroyables ?? [])
    report.AppendLine($"  monument '{placed.Name}' of {placed.Owner}: box {placed.Box}");
foreach (var placed in built.ResolvedIntent.Wools ?? [])
{
    report.AppendLine($"  wool of {placed.Owner} at ({placed.Spawn.X}, {placed.Spawn.Y}, {placed.Spawn.Z}) on layer '{placed.Layer}', region {string.Join(" ", placed.Protection)}");
    foreach (var seat in placed.Monuments)
        report.AppendLine($"    wool monument for {seat.Team} at ({seat.Location.X}, {seat.Location.Y}, {seat.Location.Z})");
}
report.AppendLine($"  world spawn (observer) at ({built.SpawnX}, {built.SpawnY}, {built.SpawnZ})");
foreach (var placed in built.ResolvedIntent.Wools ?? [])
    report.AppendLine($"  wool room of {placed.Owner}: {Frame(WorldBuilder.WoolFrame(placed, options.Shells.Wool))}");
foreach (var placed in built.ResolvedIntent.Spawns)
    report.AppendLine($"  spawn room of {placed.Team}: {Frame(WorldBuilder.SpawnRoom(placed, options.Shells.Spawn).Frame)}");
foreach (var route in built.Provenance.Routes)
{
    report.AppendLine($"  route {route.Owner}: from ({route.From.X}, {route.From.Z}) to ({route.To.X}, {route.To.Z}), {route.Line.Count} points, {route.Paved.Count} courses paved");
    foreach (var end in new[] { route.From, route.To })
    {
        var nearest = built.Provenance.Claims
            .Where(claim => claim.Pass == ProvenancePass.Structure && claim.Owner is { Kind: "spawn" or "wool" or "destroyable" })
            .Select(claim => (claim.Cell, claim.Owner, Reach: Math.Max(Math.Abs(claim.Cell.X - end.X), Math.Abs(claim.Cell.Z - end.Z))))
            .OrderBy(claim => claim.Reach).FirstOrDefault();
        report.AppendLine($"    end ({end.X}, {end.Z}): the record claims it for {built.Provenance.PassAt(end.X, end.Z)} {built.Provenance.OwnerAt(end.X, end.Z)}; "
            + (nearest.Owner is { } owner ? $"nearest objective or spawn column ({nearest.Cell.X}, {nearest.Cell.Z}) of {owner}, {nearest.Reach} blocks off" : "no objective or spawn column"));
    }
}

if (composed.Xml is { } xml)
{
    var parsed = MapParser.ParseXmlString(xml);
    report.AppendLine();
    report.AppendLine($"map.xml read back by MapParser: {parsed.Wools.Count} wools, {parsed.Destroyables.Count} destroyables, {parsed.Spawns.Count} spawns, gamemodes {string.Join(" ", parsed.DeclaredGamemode)}");
}

// ── Verification by numbers ───────────────────────────────────────────────────────────────────────────────
report.AppendLine();
report.AppendLine("Verification:");
if (composed.Xml is { } written)
{
    var parsedBack = MapParser.ParseXmlString(written);
    report.AppendLine($"  objectives stated {intent.Wools?.Count ?? 0} wools + {intent.Destroyables?.Count ?? 0} monuments + {intent.Spawns.Count} spawns; "
        + $"in the XML {parsedBack.Wools.Count} + {parsedBack.Destroyables.Count} + {parsedBack.Spawns.Count}");
}
long readBack = 0, differing = 0;
foreach (var mca in Directory.GetFiles(Path.Combine(mapDir, "region"), "*.mca"))
    foreach (var chunk in AnvilRegion.ReadChunks(mca))
        foreach (var block in AnvilRegion.Blocks(chunk))
        {
            readBack++;
            if (built.World.GetBlock(block.X, block.Y, block.Z) != (block.Id, block.Data)) differing++;
        }
var builtBlocks = AnvilRegion.FromWorld(built.World).Sum(chunk => AnvilRegion.Blocks(chunk).LongCount());
report.AppendLine($"  world read back from region/: {readBack} blocks against {builtBlocks} built, {differing} differing");

var laid = steps.Laid;
var lost = new List<(int X, int Y, int Z, int Id)>();
foreach (var (x, z) in steps.Cells())
    for (var y = steps.Origin.Y; y < top; y++)
        if (steps.BlockAt(laid, x, y, z).Id == 7 && built.World.GetBlock(x, y, z).Id != 7)
            lost.Add((x, y, z, built.World.GetBlock(x, y, z).Id));
report.AppendLine($"  bedrock of the hand-over not bedrock after the build: {lost.Count}"
    + string.Concat(lost.Take(12).Select(block => $" ({block.X}, {block.Y}, {block.Z})->{block.Id}")));

foreach (var placed in built.ResolvedIntent.Spawns)
{
    var hall = WorldBuilder.SpawnRoom(placed, options.Shells.Spawn).Frame;
    bool InHall((int X, int Y, int Z) course, bool interior) => interior
        ? course.X >= hall.InteriorMinX && course.X < hall.InteriorMaxX && course.Z >= hall.InteriorMinZ && course.Z < hall.InteriorMaxZ
        : course.X >= hall.MinX && course.X < hall.MaxX && course.Z >= hall.MinZ && course.Z < hall.MaxZ;
    var paved = built.Provenance.Routes.SelectMany(route => route.Paved).ToList();
    report.AppendLine($"  road paving in {placed.Team}'s spawn hall (x {hall.MinX}..{hall.MaxX - 1}, z {hall.MinZ}..{hall.MaxZ - 1}): "
        + $"{paved.Count(course => InHall(course, false))} courses on its footprint, {paved.Count(course => InHall(course, true))} inside its walls: "
        + string.Join(" ", paved.Where(course => InHall(course, false)).Select(course => $"({course.X}, {course.Y}, {course.Z}){(InHall(course, true) ? " inside" : "")} {built.World.GetBlock(course.X, course.Y, course.Z).Id} under {built.World.GetBlock(course.X, course.Y + 1, course.Z).Id}")));
}
foreach (var placed in built.ResolvedIntent.Destroyables ?? [])
{
    if (placed.Box is not { } box) continue;
    var (cx, cz) = (box.MinX, box.MinZ);
    var plateBlocks = new List<(int Y, int Count)>();
    for (var y = box.MinY - 1; y >= Math.Max(0, box.MinY - 12); y--)
    {
        var count = 0;
        for (var x = cx - 2; x <= cx + 2; x++)
            for (var z = cz - 2; z <= cz + 2; z++)
                if (built.World.GetBlock(x, y, z).Id == 7) count++;
        if (count > 0) plateBlocks.Add((y, count));
    }
    var onPlate = built.Provenance.Routes.SelectMany(route => route.Paved)
        .Where(course => Math.Abs(course.X - cx) <= 2 && Math.Abs(course.Z - cz) <= 2).ToList();
    report.AppendLine($"  {placed.Owner}'s monument at ({cx}, {cz}): bedrock under it by course {string.Join(", ", plateBlocks.Select(entry => $"y {entry.Y}: {entry.Count}"))}; "
        + $"road paving over the plate's 5 by 5: {onPlate.Count} courses, at y {string.Join("/", onPlate.Select(course => course.Y).Distinct().Order())}");
}

var sections = spaces.Where(space => space.Layer.StartsWith("wool-section", StringComparison.Ordinal)).ToList();
var handedReach = SkyReach(steps.World(laid));
var builtReach = SkyReach(built.World);
bool InSection((int X, int Y, int Z) cell) => sections.Any(space =>
    cell.X >= space.Box.MinX && cell.X <= space.Box.MaxX && cell.Z >= space.Box.MinZ && cell.Z <= space.Box.MaxZ);
var newlyReached = builtReach.Where(cell => InSection(cell) && !handedReach.Contains(cell)).ToList();
report.AppendLine($"  air the sky reaches inside the wool sections: {handedReach.Count(InSection)} on the hand-over, "
    + $"{builtReach.Count(InSection)} after the build, {newlyReached.Count} reached only after it"
    + string.Concat(newlyReached.Take(8).Select(cell => $" ({cell.X}, {cell.Y}, {cell.Z})")));

// ── The row: every step, then every stage of the build ────────────────────────────────────────────────────
// A stage of the build the record shows writing nothing on this map stands in the row as a copy of the one before
// it, so it is left out; every step of the hand-over stands, its marks included.
var wroteSomething = built.Provenance.Steps.Where(step => step.Spans.Count > 0).Select(step => step.Stage).ToHashSet();
var leftOut = StagedWorld.Stages.Where(stage => !wroteSomething.Contains(stage)).ToList();
var stages = StagedWorld.StagesOf(steps).Where(stage => !leftOut.Contains(stage)).ToList();
var staged = StagedWorld.SideBySide(stages, stage => StagedWorld.BuildAt(steps, spaces, intent, options, stage));
if (Directory.Exists(stagesDir)) Directory.Delete(stagesDir, recursive: true);
WorldFolder.WriteWorld(stagesDir, $"{Name} stages", staged.World, (staged.SpawnX, staged.SpawnY, staged.SpawnZ),
                       DateTimeOffset.UtcNow.ToUnixTimeMilliseconds());
File.WriteAllText(Path.Combine(stagesDir, "stages.json"), JsonSerializer.Serialize(new
{
    stages = staged.Copies.Select((copy, i) => new { number = i + 1, stage = copy.Stage, offsetX = copy.OffsetX }),
    leftOut = leftOut.Select(stage => new
    {
        stage,
        why = "the build record shows this stage writing no block on this map, so its copy would stand identical to the one before it",
    }),
}, new JsonSerializerOptions { WriteIndented = true }));
report.AppendLine();
report.AppendLine("The row (stage, x offset):");
for (var i = 0; i < staged.Copies.Count; i++)
    report.AppendLine($"  {i + 1,2}. {staged.Copies[i].Stage}  +{staged.Copies[i].OffsetX}");
report.AppendLine($"  left out, writing nothing on this map: {(leftOut.Count == 0 ? "none" : string.Join(", ", leftOut))}");

// ── Pictures: each stage from above and from the south-east, and the finished map's hollows ──────────────
Directory.CreateDirectory(renders);
var pictures = new List<(string File, string Facing)>();
void Picture(string file, byte[] png, string facing)
{
    File.WriteAllBytes(Path.Combine(renders, file), png);
    pictures.Add((file, facing));
}
foreach (var stale in Directory.GetFiles(renders, "*.png")) File.Delete(stale);
var overlaps = 0;
(int MinX, int MaxX)? previous = null;
for (var i = 0; i < stages.Count; i++)
{
    var stood = StagedWorld.BuildAt(steps, spaces, intent, options, stages[i]);
    if (stood.World.ChunkBounds is { } bounds)
    {
        var extent = (MinX: bounds.MinX + staged.Copies[i].OffsetX, MaxX: bounds.MaxX + staged.Copies[i].OffsetX);
        if (previous is { } last && extent.MinX <= last.MaxX) overlaps++;
        previous = extent;
    }
    var asBuilt = new BuiltWorld(stood.World, stood.SpawnX, stood.SpawnY, stood.SpawnZ, intent, new WorldProvenance(), options.Shells);
    var label = $"{i + 1:00}-{Slug(stages[i])}";
    if (TopDownRender.Png(stood.World, null, 4, null, $"{Name} {stages[i]}") is { } plan)
        Picture($"{label}-top.png", plan, "top");
    if (BoardIsometric.Isometric(asBuilt, 0, 3, $"{Name} {stages[i]}") is { } iso)
        Picture($"{label}-iso.png", iso, $"iso:{BoardIsometric.Corners[0]}");
}
report.AppendLine($"  copies in the row that overlap the one before: {overlaps}");
if (BoardIsometric.XRay(built, 0, 3, $"{Name} finished") is { } xray)
    Picture("finished-xray.png", xray.Png, $"iso:{BoardIsometric.Corners[0]}");

// ── Pictures of the finished map (team red's half): from the north-west and the north-east, the north face with
// the attackers' entry, the hall with its roof taken off, the spawn and its houses, trees close, the snow on the
// hill, and cuts across and along the section ───────────────────────────────────────────────────────────────
var half = new BlockBox(steps.Origin.X, 0, 0, steps.Origin.X + steps.Size.X - 1, 63, steps.Origin.Z + steps.Size.Z - 1);
(string File, int Quarter, int Scale, BlockBox Box)[] views =
[
    ("finished-half-from-north-west", 2, 4, half),
    ("finished-half-from-north-east", 1, 4, half),
    .. finish.GetProperty("views").EnumerateArray().Select(view => (view.GetProperty("file").GetString()!,
        BoardIsometric.Corners.ToList().IndexOf(view.GetProperty("corner").GetString()!), view.GetProperty("scale").GetInt32(), BoxOf6(view.GetProperty("box")))),
];
foreach (var (file, quarter, scale, box) in views)
    if (BoardIsometric.Isometric(built, quarter, scale, $"{Name} {file}", box) is { } view)
        Picture($"{file}.png", view, $"iso:{BoardIsometric.Corners[quarter]}");
if (TopDownRender.Png(staged.World, null, 1, null, $"{Name} the row of stages") is { } row)
    Picture("row-of-stages-top.png", row, "top");
if (BoardIsometric.Isometric(new BuiltWorld(staged.World, staged.SpawnX, staged.SpawnY, staged.SpawnZ, intent, new WorldProvenance(), options.Shells),
        1, 1, $"{Name} the row of stages") is { } rowIso)
    Picture("row-of-stages-iso.png", rowIso, $"iso:{BoardIsometric.Corners[1]}");
(string File, SectionAxis Axis, int From, int To, int At)[] cuts = [.. finish.GetProperty("cuts").EnumerateArray().Select(cut =>
    (cut.GetProperty("file").GetString()!, Enum.Parse<SectionAxis>(cut.GetProperty("axis").GetString()!),
     cut.GetProperty("from").GetInt32(), cut.GetProperty("to").GetInt32(), cut.GetProperty("at").GetInt32()))];
foreach (var (file, axis, from, to, at) in cuts)
    if (SectionRender.Png(built.World, axis, from, to, at, 8, 0, 48) is { } cut)
        Picture($"finished-section-{file}.png", cut, $"section:{axis}");
var sectionBox = BoxOf6(finish.GetProperty("xray"));
if (BoardIsometric.XRay(built, 0, 5, $"{Name} the wool section", sectionBox) is { } sectionXray)
    Picture("finished-xray-wool-section.png", sectionXray.Png, $"iso:{BoardIsometric.Corners[0]}");

// Every picture takes a compass: the board's north on it, as the view turns it.
var compass = System.Diagnostics.Process.Start(new System.Diagnostics.ProcessStartInfo("python3", Path.Combine(here, "compass.py"))
{
    RedirectStandardInput = true,
})!;
foreach (var (file, facing) in pictures) compass.StandardInput.WriteLine($"{Path.Combine(renders, file)}\t{facing}");
compass.StandardInput.Close();
compass.WaitForExit();
if (compass.ExitCode != 0) exit = 1;

File.WriteAllText(Path.Combine(mapDir, "findings.txt"), report.ToString());
Console.WriteLine(report);
return exit;

// ── Helpers ────────────────────────────────────────────────────────────────────────────────────────────────
IEnumerable<JsonElement> Each(string field) =>
    objectives.TryGetProperty(field, out var list) && list.ValueKind == JsonValueKind.Array ? list.EnumerateArray() : [];

static (int X, int Y, int Z) Xyz(JsonElement array) => (array[0].GetInt32(), array[1].GetInt32(), array[2].GetInt32());

(double X, double Z) Fan(double x, double z, int image) => Symmetry.Point(x, z, mode, centreX, centreZ, image);

(int X, int Z) Cell(int x, int z, int image)
{
    var (fx, fz) = Fan(x + 0.5, z + 0.5, image);
    return ((int)Math.Floor(fx), (int)Math.Floor(fz));
}

Rect FannedRect(JsonElement box, int image)
{
    var (ax, az) = Cell(box[0][0].GetInt32(), box[0][1].GetInt32(), image);
    var (bx, bz) = Cell(box[1][0].GetInt32(), box[1][1].GetInt32(), image);
    return new Rect(Math.Min(ax, bx), Math.Min(az, bz), Math.Max(ax, bx) + 1, Math.Max(az, bz) + 1);
}

static string SpaceLayer(string placeId, int image) => image == 0 ? placeId : $"{placeId} {image + 1}";

static string Slug(string stage) => new([.. stage.ToLowerInvariant().Select(c => char.IsLetterOrDigit(c) ? c : '-')]);

HashSet<(int X, int Y, int Z)> SkyReach(VoxelWorld world)
{
    var (minX, minZ) = (steps.Origin.X - 1, steps.Origin.Z - 1);
    var (maxX, maxZ) = (steps.Origin.X + steps.Size.X, steps.Origin.Z + steps.Size.Z);
    var reached = new HashSet<(int X, int Y, int Z)>();
    var frontier = new Queue<(int X, int Y, int Z)>();
    for (var x = minX; x <= maxX; x++)
        for (var z = minZ; z <= maxZ; z++)
            if (reached.Add((x, top, z))) frontier.Enqueue((x, top, z));
    while (frontier.Count > 0)
    {
        var (x, y, z) = frontier.Dequeue();
        foreach (var (dx, dy, dz) in new[] { (1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1) })
        {
            var next = (X: x + dx, Y: y + dy, Z: z + dz);
            if (next.X < minX || next.X > maxX || next.Z < minZ || next.Z > maxZ || next.Y < 0 || next.Y > top) continue;
            if (world.GetBlock(next.X, next.Y, next.Z).Id != 0 || !reached.Add(next)) continue;
            frontier.Enqueue(next);
        }
    }
    return reached;
}

static string Frame(RoomFrame frame) =>
    $"blocks x {frame.MinX}..{frame.MaxX - 1}, z {frame.MinZ}..{frame.MaxZ - 1}; pad x {frame.Pad.MinX}..{frame.Pad.MinX + frame.Pad.Size - 1}, "
    + $"z {frame.Pad.MinZ}..{frame.Pad.MinZ + frame.Pad.Size - 1} (centre {frame.Pad.CenterX}, {frame.Pad.CenterZ}); doors "
    + string.Join(", ", frame.Doors.Select(door => $"{door.Edge} from {door.Lo} for {door.Width}{(door.Line is { } line ? $" on line {line}" : "")}"));

void Section(string title, Findings findings)
{
    report.AppendLine();
    report.AppendLine($"{title}: {findings.Count}");
    foreach (var finding in findings)
        report.AppendLine($"  [{finding.Severity}] {finding.Rule} {finding.Message}");
}

static string? KindOf(JsonElement place) => place.TryGetProperty("kind", out var kind) ? kind.GetString() : null;

static Cells BoxOf(JsonElement place)
{
    var corners = place.GetProperty("points");
    return new Cells(corners[0][0].GetInt32(), corners[0][1].GetInt32(), corners[1][0].GetInt32(), corners[1][1].GetInt32());
}

static List<(double X, double Z)> RingOf(JsonElement place) =>
    [.. place.GetProperty("points").EnumerateArray().Select(point => (point[0].GetDouble(), point[1].GetDouble()))];

static List<(double X, double Z)> LineOf(JsonElement place) =>
    [.. place.GetProperty("points").EnumerateArray().Select(point => (point[0].GetDouble() + 0.5, point[1].GetDouble() + 0.5))];

static bool Inside(List<(double X, double Z)> ring, double x, double z)
{
    var inside = false;
    for (int i = 0, j = ring.Count - 1; i < ring.Count; j = i++)
        if ((ring[i].Z > z) != (ring[j].Z > z)
            && x < (ring[j].X - ring[i].X) * (z - ring[i].Z) / (ring[j].Z - ring[i].Z) + ring[i].X)
            inside = !inside;
    return inside;
}

static bool Near(int x, int z, int reach, Func<double, double, bool> holds)
{
    for (var dx = -reach; dx <= reach; dx++)
        for (var dz = -reach; dz <= reach; dz++)
            if (holds(x + dx + 0.5, z + dz + 0.5)) return true;
    return false;
}

static double Distance(double x, double z, (double X, double Z) from, (double X, double Z) to)
{
    var (dx, dz) = (to.X - from.X, to.Z - from.Z);
    var length = dx * dx + dz * dz;
    var along = length == 0 ? 0 : Math.Clamp(((x - from.X) * dx + (z - from.Z) * dz) / length, 0, 1);
    return Math.Sqrt(Math.Pow(x - from.X - along * dx, 2) + Math.Pow(z - from.Z - along * dz, 2));
}

(int X, int Z) Red(int x, int z) => z >= 0 ? (x, z) : steps.Board.Image(x, z, 1);

static BlockBox BoxOf6(JsonElement box) =>
    new(box[0].GetInt32(), box[1].GetInt32(), box[2].GetInt32(), box[3].GetInt32(), box[4].GetInt32(), box[5].GetInt32());

readonly record struct Cells(int MinX, int MinZ, int MaxX, int MaxZ)
{
    public bool Holds(int x, int z) => x >= MinX && x <= MaxX && z >= MinZ && z <= MaxZ;
    public Cells Grown(int by) => new(MinX - by, MinZ - by, MaxX + by, MaxZ + by);
}

