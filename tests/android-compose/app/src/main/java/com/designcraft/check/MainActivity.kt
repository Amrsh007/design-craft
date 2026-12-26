package com.designcraft.check

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import com.designcraft.check.generated.AllThemes
import com.designcraft.check.generated.ThemeEntry

// One sample card per exported theme: colour scheme, type scale, shapes and the tap target.
class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            LazyColumn(
                modifier = Modifier.fillMaxWidth(),
                verticalArrangement = Arrangement.spacedBy(12.dp),
            ) {
                items(AllThemes, key = { it.id }) { entry -> ThemeSample(entry) }
            }
        }
    }
}

@Composable
private fun ThemeSample(entry: ThemeEntry) {
    entry.wrap {
        Surface(color = MaterialTheme.colorScheme.background, modifier = Modifier.fillMaxWidth()) {
            Card(shape = MaterialTheme.shapes.medium, modifier = Modifier.padding(16.dp)) {
                Column(modifier = Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    Text(entry.label, style = MaterialTheme.typography.titleLarge)
                    Text(
                        "${entry.id} · ${if (entry.dark) "dark" else "light"}",
                        style = MaterialTheme.typography.labelMedium,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                    Text("Body text in the theme's own ink.", style = MaterialTheme.typography.bodyLarge)
                    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        Button(onClick = {}, modifier = Modifier.heightIn(min = entry.minTapTarget)) { Text("Continue") }
                        OutlinedButton(onClick = {}, modifier = Modifier.heightIn(min = entry.minTapTarget)) { Text("Details") }
                    }
                }
            }
        }
    }
}
