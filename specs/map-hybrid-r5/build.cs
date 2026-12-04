#:project ../../../pgm-studio/src/PgmStudio.Export/PgmStudio.Export.csproj
#:property TreatWarningsAsErrors=true
#:property PublishAot=false

// map-hybrid-r5: the studio's build over a stepwise ground handed over as files.
//   dotnet run build.cs [handover-dir]
// The hand-over directory defaults to freeform/lib/studies/dtm-plot/handover/map-hybrid-r5/. Writes
// maps/mixed/map-hybrid-r5/ (world + map.xml + findings.txt), maps/mixed/map-hybrid-r5-stages/ (every step
// and every build stage in a row) and specs/map-hybrid-r5/renders/.

using System.Text;
using System.Text.Json;
using PgmStudio.Analysis.Playability;
using PgmStudio.Domain;
using PgmStudio.Export;
using PgmStudio.Geom;
using PgmStudio.Minecraft.Anvil;
using PgmStudio.Minecraft.Dressing;
using PgmStudio.Minecraft.Painting;
using PgmStudio.Minecraft.Render;
using PgmStudio.Pgm;
using PgmStudio.Pgm.Authoring;
using PgmStudio.Pgm.Sketch;
using PgmStudio.Vocabulary;

var here = (string)AppContext.GetData("EntryPointFileDirectoryPath")!;
var repository = Path.GetFullPath(Path.Combine(here, "..", ".."));
var handovers = Path.Combine(repository, "freeform", "lib", "studies", "dtm-plot", "handover");
var handover = Path.GetFullPath(args.Length > 0 ? args[0]
    : Path.Combine(handovers, "map-hybrid-r5"));
var renders = Path.Combine(here, "renders");
var mapDir = Path.Combine(repository, "maps", "mixed", "map-hybrid-r5");
var stagesDir = Path.Combine(repository, "maps", "mixed", "map-hybrid-r5-stages");
const string Name = "map-hybrid-r5";

Console.WriteLine($"hand-over: {handover}");
var steps = StepwiseGround.Read(handover);
using var placesDoc = JsonDocument.Parse(File.ReadAllBytes(Path.Combine(handover, "places.json")));
using var objectivesDoc = JsonDocument.Parse(File.ReadAllBytes(Path.Combine(handover, "objectives.json")));
var objectives = objectivesDoc.RootElement;
var mode = steps.Symmetry;
var (centreX, centreZ) = (steps.CentreX, steps.CentreZ);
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

// ── What the stages after the ground read: the studio's own shells, the symmetry, and one plain theme ─────
var slope = TerrainThemeJson.DeserializeMaterial(
    """{"kind":"layered","axis":"slope","stack":{"ending":"hold","bands":[{"material":{"kind":"solid","id":2,"data":0},"thickness":35},{"material":{"kind":"solid","id":3,"data":1},"thickness":15},{"material":{"kind":"solid","id":1,"data":0},"thickness":45}]}}""");
var theme = new TerrainTheme { Surface = new TopBand(slope, Depth: 1), Rim = new TopBand(slope, Depth: 1) };
var paint = new CellPaint(theme);
var bare = new CellPaint(TerrainTheme.Default);

// Every road and path of the hand-over, paved by the studio's own stroke at the road's width, in the stroke's own
// gravel; the dressing fans each through the symmetry.
var roadWidth = 3.0;
var roads = new List<PlacedProp>();
uint roadSeed = 1;
foreach (var place in placesDoc.RootElement.GetProperty("places").EnumerateArray())
{
    var kind = place.TryGetProperty("kind", out var stated) ? stated.GetString() : null;
    if (kind is not ("road" or "path")) continue;
    roads.Add(new StrokeProp
    {
        Id = place.GetProperty("id").GetString()!, Seed = roadSeed++, Radius = roadWidth / 2, ClaimsGround = true,
        Points = [.. place.GetProperty("points").EnumerateArray().Select(point => new[] { point[0].GetDouble() + 0.5, point[1].GetDouble() + 0.5 })],
    });
}
var options = new BuildOptions(
    RoomStyleScope.StylesOf((SketchLayout?)null), new DressingSymmetry(mode, centreX, centreZ),
    (layer, _, _) => layer == SketchLayer.GroundId ? paint : bare, [], roads, [], null, null);

// ── The finished map ───────────────────────────────────────────────────────────────────────────────────────
var built = WorldBuilder.BuildOn(BuildGround.OfSteps(steps, spaces), intent, options);
var doc = new Dictionary<string, object?>
{
    ["name"] = Name, ["version"] = "1.0.0",
    ["objective"] = "Destroy the enemy's monuments and capture the wool from under their side of the board.",
};
var composed = MapExportComposer.ComposeBuilt(doc, built, intent);
var report = new StringBuilder();
report.AppendLine($"{Name}, built over the stepwise ground '{steps.Name}' from {handover}");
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

long markersAtZero = 0, markersAbove = 0, markersHanded = 0;
foreach (var (x, z) in steps.Cells())
    for (var y = steps.Origin.Y; y < top; y++)
    {
        if (steps.BlockAt(laid, x, y, z).Id == 36) markersHanded++;
        if (built.World.GetBlock(x, y, z).Id != 36) continue;
        if (y == 0) markersAtZero++; else markersAbove++;
    }
report.AppendLine($"  block 36: {markersHanded} on the hand-over; after the build {markersAtZero} at y 0 and {markersAbove} above it");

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
        File.WriteAllBytes(Path.Combine(renders, $"{label}-top.png"), plan);
    if (BoardIsometric.Isometric(asBuilt, 0, 3, $"{Name} {stages[i]}") is { } iso)
        File.WriteAllBytes(Path.Combine(renders, $"{label}-iso.png"), iso);
}
report.AppendLine($"  copies in the row that overlap the one before: {overlaps}");
if (BoardIsometric.XRay(built, 0, 3, $"{Name} finished") is { } xray)
    File.WriteAllBytes(Path.Combine(renders, "finished-xray.png"), xray.Png);

// ── Pictures of the finished map for the walk: the way in, cut by cut; across the lane; the section's
// hollows; the entrance stair; the spawn and the stair up beside it (team red's half) ────────────────────
(string File, SectionAxis Axis, int From, int To, int At)[] cuts =
[
    ("way-in-1-road-end-stair-gate-gap-first-leg", SectionAxis.AlongZ, 16, 52, -15),
    ("way-in-2-first-leg-to-the-corner", SectionAxis.AlongX, -36, -6, 44),
    ("way-in-3-second-leg-and-room", SectionAxis.AlongZ, 36, 98, -23),
    ("across-the-lane", SectionAxis.AlongX, -40, -6, 62),
];
foreach (var (file, axis, from, to, at) in cuts)
    if (SectionRender.Png(built.World, axis, from, to, at, 8, 0, 48) is { } cut)
        File.WriteAllBytes(Path.Combine(renders, $"finished-section-{file}.png"), cut);
var sectionBox = new BlockBox(-40, 0, 18, -4, 48, 98);
if (BoardIsometric.XRay(built, 0, 5, $"{Name} the wool section", sectionBox) is { } sectionXray)
    File.WriteAllBytes(Path.Combine(renders, "finished-xray-wool-section.png"), sectionXray.Png);
foreach (var quarter in new[] { 0, 3 })
    if (BoardIsometric.Isometric(built, quarter, 7, $"{Name} the entrance stair", new BlockBox(-22, 6, 16, -8, 30, 38)) is { } stair)
        File.WriteAllBytes(Path.Combine(renders, $"finished-iso-entrance-stair-{BoardIsometric.Corners[quarter]}.png"), stair);
if (BoardIsometric.Isometric(built, 0, 6, $"{Name} the spawn and the stair up", new BlockBox(-18, 0, 76, 26, 60, 98)) is { } spawnIso)
    File.WriteAllBytes(Path.Combine(renders, "finished-iso-spawn-and-second-stair.png"), spawnIso);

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
