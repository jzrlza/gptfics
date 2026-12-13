package com.jzjz.travelessentials

import android.content.Context
import android.content.res.Resources
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.BackHandler
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.annotation.DrawableRes
import androidx.compose.foundation.Image
import androidx.compose.foundation.clickable
import androidx.compose.foundation.text.selection.SelectionContainer
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.LazyRow
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.pager.HorizontalPager
import androidx.compose.foundation.pager.rememberPagerState
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.Checkbox
import androidx.compose.material3.FilterChip
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.produceState
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.tooling.preview.Preview
import androidx.compose.ui.unit.dp
import com.jzjz.travelessentials.ui.theme.TravelEssentialsTheme
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

private const val PREFS = "packing"
private const val PACKED = "packed"

private data class Entry(val key: String, val category: Category, val item: Item)

// Every item gets a unique key. A repeated name becomes "name#2", "name#3",
// because two rows with the same key would crash the list.
private val ENTRIES: List<Entry> = buildList {
    val seen = mutableMapOf<String, Int>()
    CATEGORIES.forEach { category ->
        category.items.forEach { item ->
            val base = "${category.name}/${item.name}"
            val number = (seen[base] ?: 0) + 1
            seen[base] = number
            add(Entry(if (number == 1) base else "$base#$number", category, item))
        }
    }
}

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        setContent {
            TravelEssentialsTheme {
                TravelApp()
            }
        }
    }
}

/** Holds the app state and switches between the list and the detail screen. */
@Composable
fun TravelApp() {
    val context = LocalContext.current
    val prefs = remember { context.getSharedPreferences(PREFS, Context.MODE_PRIVATE) }
    var packed by remember {
        mutableStateOf(prefs.getStringSet(PACKED, emptySet()).orEmpty().toSet())
    }

    fun save(new: Set<String>) {
        packed = new
        prefs.edit().putStringSet(PACKED, new).apply()
    }

    fun toggle(key: String) = save(if (key in packed) packed - key else packed + key)

    // rememberSaveable keeps the screen, search and category when the phone rotates.
    var openKey by rememberSaveable { mutableStateOf<String?>(null) }
    var query by rememberSaveable { mutableStateOf("") }
    var chosen by rememberSaveable { mutableStateOf<String?>(null) }  // null = all

    val open = ENTRIES.firstOrNull { it.key == openKey }

    Scaffold(modifier = Modifier.fillMaxSize()) { innerPadding ->
        val modifier = Modifier.padding(innerPadding)
        if (open == null) {
            ListScreen(
                packed = packed,
                query = query,
                onQuery = { query = it },
                chosen = chosen,
                onChoose = { chosen = it },
                onToggle = ::toggle,
                onOpen = { openKey = it },
                onClear = { save(emptySet()) },
                modifier = modifier,
            )
        } else {
            val key = open.key
            BackHandler { openKey = null }
            DetailScreen(
                item = open.item,
                isPacked = key in packed,
                onToggle = { toggle(key) },
                onBack = { openKey = null },
                modifier = modifier,
            )
        }
    }
}

@Composable
fun ListScreen(
    packed: Set<String>,
    query: String,
    onQuery: (String) -> Unit,
    chosen: String?,
    onChoose: (String?) -> Unit,
    onToggle: (String) -> Unit,
    onOpen: (String) -> Unit,
    onClear: () -> Unit,
    modifier: Modifier = Modifier,
) {
    var confirmClear by remember { mutableStateOf(false) }
    val total = ENTRIES.size
    val done = ENTRIES.count { it.key in packed }
    val selected = CATEGORIES.firstOrNull { it.name == chosen }
    val search = query.trim()

    // A search looks through every category.
    val visible = ENTRIES
        .filter { search.isNotEmpty() || selected == null || it.category.name == selected.name }
        .filter {
            it.item.name.contains(search, ignoreCase = true) ||
                    it.item.description.contains(search, ignoreCase = true)
        }
        .groupBy { it.category.name }

    Column(modifier = modifier.fillMaxSize()) {
        Row(
            modifier = Modifier.padding(horizontal = 16.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Text(
                "$done of $total packed",
                style = MaterialTheme.typography.titleLarge,
                modifier = Modifier.weight(1f),
            )
            TextButton(onClick = { confirmClear = true }) { Text("Clear ticks") }
        }
        LinearProgressIndicator(
            progress = { if (total == 0) 0f else done.toFloat() / total },
            modifier = Modifier
                .fillMaxWidth()
                .padding(horizontal = 16.dp),
        )
        OutlinedTextField(
            value = query,
            onValueChange = onQuery,
            label = { Text("Search") },
            singleLine = true,
            modifier = Modifier
                .fillMaxWidth()
                .padding(horizontal = 16.dp, vertical = 8.dp),
        )
        LazyRow(
            contentPadding = PaddingValues(horizontal = 16.dp),
            horizontalArrangement = Arrangement.spacedBy(8.dp),
        ) {
            item {
                FilterChip(
                    selected = selected == null,
                    onClick = { onChoose(null) },
                    label = { Text("All") },
                )
            }
            items(CATEGORIES) { category ->
                val count = ENTRIES.count { it.category.name == category.name && it.key in packed }
                FilterChip(
                    selected = category == selected,
                    onClick = { onChoose(category.name) },
                    label = { Text("${category.name} $count/${category.items.size}") },
                )
            }
        }

        LazyColumn(modifier = Modifier.fillMaxSize()) {
            if (visible.isEmpty()) {
                item { Text("No matching items", modifier = Modifier.padding(16.dp)) }
            }
            visible.forEach { (categoryName, list) ->
                item(key = "header:$categoryName") {
                    Text(
                        categoryName,
                        style = MaterialTheme.typography.titleMedium,
                        color = MaterialTheme.colorScheme.primary,
                        modifier = Modifier.padding(start = 16.dp, top = 16.dp, bottom = 4.dp),
                    )
                }
                items(list, key = { it.key }) { entry ->
                    ItemRow(
                        item = entry.item,
                        isPacked = entry.key in packed,
                        onToggle = { onToggle(entry.key) },
                        onOpen = { onOpen(entry.key) },
                    )
                }
            }
        }
    }

    if (confirmClear) {
        AlertDialog(
            onDismissRequest = { confirmClear = false },
            title = { Text("Clear ticks") },
            text = { Text("Untick every item?") },
            confirmButton = {
                TextButton(onClick = {
                    onClear()
                    confirmClear = false
                }) { Text("Clear") }
            },
            dismissButton = {
                TextButton(onClick = { confirmClear = false }) { Text("Cancel") }
            },
        )
    }
}

@Composable
private fun ItemRow(item: Item, isPacked: Boolean, onToggle: () -> Unit, onOpen: () -> Unit) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .clickable(onClick = onOpen)
            .padding(horizontal = 8.dp, vertical = 4.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Checkbox(checked = isPacked, onCheckedChange = { onToggle() })
        Text(item.name, modifier = Modifier.weight(1f))
        item.images.firstOrNull()?.let { image ->
            DrawableImage(image, maxPixels = 200, modifier = Modifier.size(48.dp))
        }
        Spacer(Modifier.width(8.dp))
    }
}

@Composable
fun DetailScreen(
    item: Item,
    isPacked: Boolean,
    onToggle: () -> Unit,
    onBack: () -> Unit,
    modifier: Modifier = Modifier,
) {
    Column(
        modifier = modifier
            .fillMaxSize()
            .verticalScroll(rememberScrollState())
            .padding(16.dp),
    ) {
        TextButton(onClick = onBack) { Text("← Back") }
        Text(item.name, style = MaterialTheme.typography.headlineSmall)
        Spacer(Modifier.height(12.dp))

        if (item.chinese.isNotEmpty() || item.thai.isNotEmpty()) {
            NameCard(item)
            Spacer(Modifier.height(12.dp))
        }

        if (item.images.isNotEmpty()) {
            ImageGallery(item)
            Spacer(Modifier.height(12.dp))
        }

        Text(item.description.ifEmpty { "No description." })
        Spacer(Modifier.height(24.dp))
        Button(onClick = onToggle, modifier = Modifier.fillMaxWidth()) {
            Text(if (isPacked) "Unpack" else "Mark as packed")
        }
    }
}

/** Chinese name, pinyin and Thai. Long-press to copy. */
@Composable
private fun NameCard(item: Item) {
    Card(modifier = Modifier.fillMaxWidth()) {
        SelectionContainer {
            Column(modifier = Modifier.padding(16.dp)) {
                if (item.chinese.isNotEmpty()) {
                    Text(item.chinese, style = MaterialTheme.typography.headlineMedium)
                }
                if (item.pinyin.isNotEmpty()) {
                    Text(item.pinyin, color = MaterialTheme.colorScheme.primary)
                }
                if (item.thai.isNotEmpty()) {
                    Text(item.thai, style = MaterialTheme.typography.titleMedium)
                }
            }
        }
    }
}

/** Swipe, or use the arrows, to see all pictures of an item. */
@Composable
private fun ImageGallery(item: Item) {
    val pager = rememberPagerState(pageCount = { item.images.size })
    val scope = rememberCoroutineScope()

    HorizontalPager(
        state = pager,
        modifier = Modifier
            .fillMaxWidth()
            .height(260.dp),
    ) { page ->
        DrawableImage(
            item.images[page],
            maxPixels = 1280,
            contentDescription = "${item.name}, picture ${page + 1}",
            modifier = Modifier.fillMaxSize(),
        )
    }

    if (item.images.size > 1) {
        Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.Center,
            verticalAlignment = Alignment.CenterVertically,
        ) {
            TextButton(
                onClick = { scope.launch { pager.animateScrollToPage(pager.currentPage - 1) } },
                enabled = pager.currentPage > 0,
            ) { Text("◀") }
            Text("${pager.currentPage + 1} of ${item.images.size}")
            TextButton(
                onClick = { scope.launch { pager.animateScrollToPage(pager.currentPage + 1) } },
                enabled = pager.currentPage < item.images.size - 1,
            ) { Text("▶") }
        }
    }
}

/**
 * Shows a drawable. Photos are decoded at a reduced size, so large camera
 * pictures in res/drawable do not run the app out of memory.
 */
@Composable
private fun DrawableImage(
    @DrawableRes id: Int,
    maxPixels: Int,
    modifier: Modifier = Modifier,
    contentDescription: String? = null,
) {
    val resources = LocalContext.current.resources
    val isBitmap = remember(id) { boundsOf(resources, id).outWidth > 0 }

    if (!isBitmap) {  // vector (XML) drawables
        Image(painterResource(id), contentDescription, modifier)
        return
    }

    val bitmap by produceState<ImageBitmap?>(initialValue = null, id, maxPixels) {
        value = withContext(Dispatchers.IO) {
            decodeScaled(resources, id, maxPixels)?.asImageBitmap()
        }
    }
    val loaded = bitmap
    if (loaded != null) {
        Image(loaded, contentDescription, modifier)
    } else {
        Spacer(modifier)
    }
}

private fun boundsOf(resources: Resources, id: Int) = BitmapFactory.Options().also {
    it.inJustDecodeBounds = true
    BitmapFactory.decodeResource(resources, id, it)
}

private fun decodeScaled(resources: Resources, id: Int, maxPixels: Int): Bitmap? {
    val bounds = boundsOf(resources, id)
    var sample = 1
    while (maxOf(bounds.outWidth, bounds.outHeight) / sample > maxPixels) sample *= 2
    val options = BitmapFactory.Options().apply {
        inSampleSize = sample
        inScaled = false  // don't enlarge for screen density
    }
    return BitmapFactory.decodeResource(resources, id, options)
}

@Preview(showBackground = true)
@Composable
fun ListPreview() {
    TravelEssentialsTheme {
        ListScreen(
            packed = emptySet(),
            query = "",
            onQuery = {},
            chosen = null,
            onChoose = {},
            onToggle = {},
            onOpen = {},
            onClear = {},
        )
    }
}
