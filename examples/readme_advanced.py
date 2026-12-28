import scriptobello

@title Studio Analytics
@language es
@color #3B82F6
@hero Indicadores del proyecto

Un pequeño panel generado a partir de datos de Python.

@python
completed = 18
total = 24
progress = f"{completed / total:.0%}"
@end

@columns 3
@metric completed | Completadas
@metric total | Tareas totales
@metric progress | Progreso | Del proyecto
@end

@section Metodología
@details ¿Cómo se calcula el progreso?

```python
progress = f"{completed / total:.0%}"
```

El porcentaje se actualiza al cambiar los datos.
@end

@callout tip | Puedes copiar el código directamente.
