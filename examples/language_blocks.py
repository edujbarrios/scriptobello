import scriptobello

@title Code samples
@hero Semauri and web languages | Display snippets without executing them.

@semauri | welcome.suri
let name be "Ada".
print "Welcome, " joined with name.
@end

@typescript | greeting.ts
interface Reader { name: string }
const welcome = (reader: Reader) => "Welcome, " + reader.name;
@end

@css | greeting.css
.greeting { color: #0d9488; }
@end

@html | greeting.html
<p class="greeting">Welcome, Ada</p>
@end
