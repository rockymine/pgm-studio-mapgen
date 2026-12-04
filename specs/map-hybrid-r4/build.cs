#:project ../../../pgm-studio/src/PgmStudio.Export/PgmStudio.Export.csproj
#:property TreatWarningsAsErrors=true
#:property PublishAot=false

// map-hybrid-r4: the studio's build over a stepwise ground handed over as files.
//   dotnet run build.cs [handover-dir]
// The hand-over directory defaults to freeform/lib/studies/dtm-plot/handover/map-hybrid-r4/. Writes
// maps/mixed/map-hybrid-r4/ (world + map.xml + findings.txt), maps/mixed/map-hybrid-r4-stages/ (every step
// and every build stage in a row) and specs/map-hybrid-r4/renders/.

using System.Text;
using System.Text.Json;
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
var handover = Path.GetFullPath(args.Length > 0 ? args[0]
    : Path.Combine(repository, "freeform", "lib", "studies", "dtm-plot", "handover", "map-hybrid-r4"));
var renders = Path.Combine(here, "renders");
var mapDir = Path.Combine(repository, "maps", "mixed", "map-hybrid-r4");
var stagesDir = Path.Combine(repository, "maps", "mixed", "map-hybrid-r4-stages");
const string Name = "map-hybrid-r4";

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
    foreach (var monument in Each("monuments"))
    {
        var at = Xyz(monument.GetProperty("at"));
        var (mx, mz) = Fan(at.X + 0.5, at.Z + 0.5, image);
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
var options = new BuildOptions(
    RoomStyleScope.StylesOf((SketchLayout?)null), new DressingSymmetry(mode, centreX, centreZ),
    (_, _, _) => paint, [], [], [], null, null);

// ── The finished map ───────────────────────────────────────────────────────────────────────────────────────
var built = WorldBuilder.BuildOn(BuildGround.OfSteps(steps, spaces), intent, options);
var doc = new Dictionary<string, object?>
{
    ["name"] = Name, ["version"] = "1.0.0",
    ["objective"] = "Destroy the enemy's monuments and capture the wool from under their side of the board.",
};
foreach (var probe in (Environment.GetEnvironmentVariable("HYBRID_SECTION") ?? "").Split(';', StringSplitOptions.RemoveEmptyEntries))
{
    var p = probe.Split(',').Select(int.Parse).ToArray();
    Console.WriteLine($"section {probe} (axis {(p[0] == 0 ? "x along, z fixed" : "z along, x fixed")})");
    for (var y = p[5]; y >= p[4]; y--)
    {
        var line = new StringBuilder($"{y,3} ");
        for (var a = p[1]; a <= p[2]; a++)
        {
            var (id, _) = p[0] == 0 ? built.World.GetBlock(a, y, p[3]) : built.World.GetBlock(p[3], y, a);
            line.Append(id switch { 0 => '.', 1 => '#', 7 => 'B', 36 => 'U', 35 => 'w', 2 => 'g', 3 => 'd', 4 => 'c', 98 => 'b', _ => '?' });
        }
        Console.WriteLine(line);
    }
}
if (Environment.GetEnvironmentVariable("HYBRID_WALK") is not null)
{
    var probeDoc = new Dictionary<string, object?>(doc);
    IntentGenerator.Apply(probeDoc, built.ResolvedIntent);
    var verdict = PgmStudio.Analysis.Playability.Traversability.Check(probeDoc, BuiltWalk.Ground(built, probeDoc));
    foreach (var landing in verdict.Points) Console.WriteLine($"walk: {landing.Point} -> component {landing.Component}");
    foreach (var (x0, z0, flip) in new[] { (-32, 75, false), (31, -76, true) })
        for (var y = 10; y <= 13; y++)
        {
            Console.WriteLine($"plan y{y} from ({x0},{z0}) {(flip ? "turned" : "")}");
            for (var j = 0; j <= 18; j++)
            {
                var line = new StringBuilder();
                for (var i = 0; i <= 20; i++)
                {
                    var (x, z) = flip ? (x0 - i, z0 - j) : (x0 + i, z0 + j);
                    var id = built.World.GetBlock(x, y, z).Id;
                    line.Append(id switch { 0 => '.', 1 => '#', 7 => 'B', 36 => 'U', 35 => 'w', 2 => 'g', 3 => 'd', 54 => 'C', 52 => 'S', _ => (char)('a' + id % 26) });
                }
                Console.WriteLine(line);
            }
        }
}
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

Section("Checks, station World", Checks.Run(CheckStation.World, built));
Section("Checks, station Document", Checks.Run(CheckStation.Document, new MapDocuments(intent, null)));
Section("What the build could not raise as authored", new Findings(built.Declines));
Section("What the export remarked", new Findings(composed.Remarks ?? []));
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

if (composed.Xml is { } xml)
{
    var parsed = MapParser.ParseXmlString(xml);
    report.AppendLine();
    report.AppendLine($"map.xml read back by MapParser: {parsed.Wools.Count} wools, {parsed.Destroyables.Count} destroyables, {parsed.Spawns.Count} spawns, gamemodes {string.Join(" ", parsed.DeclaredGamemode)}");
}

// ── The row: every step, then every stage of the build ────────────────────────────────────────────────────
var stages = StagedWorld.StagesOf(steps);
var staged = StagedWorld.SideBySide(stages, stage => StagedWorld.BuildAt(steps, spaces, intent, options, stage));
if (Directory.Exists(stagesDir)) Directory.Delete(stagesDir, recursive: true);
WorldFolder.WriteWorld(stagesDir, $"{Name} stages", staged.World, (staged.SpawnX, staged.SpawnY, staged.SpawnZ),
                       DateTimeOffset.UtcNow.ToUnixTimeMilliseconds());
File.WriteAllText(Path.Combine(stagesDir, "stages.json"),
    JsonSerializer.Serialize(staged.Copies.Select(copy => new { stage = copy.Stage, offsetX = copy.OffsetX }),
                             new JsonSerializerOptions { WriteIndented = true }));
report.AppendLine();
report.AppendLine("The row (stage, x offset):");
for (var i = 0; i < staged.Copies.Count; i++)
    report.AppendLine($"  {i + 1,2}. {staged.Copies[i].Stage}  +{staged.Copies[i].OffsetX}");

// ── Pictures: each stage from above and from the south-east, and the finished map's hollows ──────────────
Directory.CreateDirectory(renders);
foreach (var stale in Directory.GetFiles(renders, "*.png")) File.Delete(stale);
for (var i = 0; i < stages.Count; i++)
{
    var stood = StagedWorld.BuildAt(steps, spaces, intent, options, stages[i]);
    var asBuilt = new BuiltWorld(stood.World, stood.SpawnX, stood.SpawnY, stood.SpawnZ, intent, new WorldProvenance(), options.Shells);
    var label = $"{i + 1:00}-{Slug(stages[i])}";
    if (TopDownRender.Png(stood.World, null, 4, null, $"{Name} {stages[i]}") is { } plan)
        File.WriteAllBytes(Path.Combine(renders, $"{label}-top.png"), plan);
    if (BoardIsometric.Isometric(asBuilt, 0, 3, $"{Name} {stages[i]}") is { } iso)
        File.WriteAllBytes(Path.Combine(renders, $"{label}-iso.png"), iso);
}
if (BoardIsometric.XRay(built, 0, 3, $"{Name} finished") is { } xray)
    File.WriteAllBytes(Path.Combine(renders, "finished-xray.png"), xray.Png);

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

void Section(string title, Findings findings)
{
    report.AppendLine();
    report.AppendLine($"{title}: {findings.Count}");
    foreach (var finding in findings)
        report.AppendLine($"  [{finding.Severity}] {finding.Rule} {finding.Message}");
}
