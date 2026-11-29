# Ruediger on how a map lands in the vote, 30 November 2026

`2026-11-30-ruediger-on-votes.jpg`: a screenshot rockymine took of the direct messages with Ruediger at 00:15 on
30 November 2026 (German time) and sent the same night. The messages, as the picture shows them:

- rockymine (end of a longer message): … bekommen wir über api.oc.tc gesagt. Das würde erstmal genügen. Da sähe man dann ggf auch einen Trend. Nur wissen wir halt leider nicht wann die Map sonst auch zum vote anstand.
- ruediger, 00:06: naja und die vote daten müsste man bereinigen irgendwie oder?
- rockymine, 00:07: Bereinigen inwiefern?
- ruediger, 00:08: naja weil ja nicht zufällig 5 maps angeboten werden sondern map nach pool also player size und was hald im pool is und dann haben alte votes einfluss darauf wie oft eine map wieder im vote landet und dann wenn sie erfolgreich ist wird sie ja auch wieder runter gesetzt und kann ne zeit lang nicht im vote vorkommen oder so
- ruediger: aber gut man könnte jedes vote ereignis relative zueineander nehmen also die 5 maps zu einander ranken und dann irgendiwe daraus was machen wobei ich glaub nciht das man da was rausbekommt das man schön ranken kann
- rockymine, 00:11: So viel Text :) Ja, das müsste man rausrechnen. Wenn man die Formel ha… (cut off)

What Ruediger describes is what PGM's source does (research `24`, section on the vote): the options come from the
pool that fits the number of players, a map's stored score from earlier votes sets its weight in the draw, and a map
that has just been played has its score cut and sits out for a while.

`vote-data-proposal.md` is the change proposed from this conversation: how the vote could reach the API through the
existing event, plugin and client, written from the public source.
