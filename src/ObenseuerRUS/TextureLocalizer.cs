using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Runtime.InteropServices;
using ObenseuerRUS.Core;
using UnityEngine;
using UnityEngine.Rendering;
using Object = UnityEngine.Object;

namespace ObenseuerRUS
{
    /// <summary>
    /// Русские надписи на текстурах игры (вывески, таблички, плакаты, экраны).
    /// Заплатки из textures.bin (Core/TexturePack) копируются на видеокарте прямо в загруженную текстуру игры
    /// (Graphics.CopyTexture), поэтому перевод сразу видят все материалы, спрайты и интерфейс, где она используется.
    /// Перед первой заплаткой те же прямоугольники копируются из оригинала в резервные текстуры: выключение —
    /// обратное копирование. Чтения с видеокарты, пересжатия и копий целых текстур нет; память — только
    /// заплатки и резервные копии загруженных сейчас текстур (обычно сотни килобайт).
    /// </summary>
    internal static class TextureLocalizer
    {
        private const string Resource = "textures.bin";
        private const double BudgetMs = 2.0;   // работа за кадр, остальное — в следующих кадрах
        private const float CheckInterval = 1f;

        private sealed class Target
        {
            public Texture2D Texture;
            public TexturePack.Texture Entry;
            public Texture2D[] Backups, Patches;
            public int Applied = -1;       // сочетание, которое сейчас в текстуре (-1 — оригинал)
            public int Limit;              // activeMipmapLimit на момент заплатки
            public int Loaded;             // loadedMipmapLevel потоковой текстуры на момент заплатки
            public bool Failed;
        }

        private static TexturePack pack;
        private static GCHandle pinned;
        private static readonly Dictionary<string, List<TexturePack.Texture>> byName = new Dictionary<string, List<TexturePack.Texture>>(StringComparer.Ordinal);
        private static readonly Dictionary<int, Target> targets = new Dictionary<int, Target>();
        private static readonly HashSet<int> seen = new HashSet<int>();
        private static readonly Queue<Target> queue = new Queue<Target>();
        private static readonly HashSet<Target> queued = new HashSet<Target>();
        private static readonly Stopwatch watch = new Stopwatch();
        private static int desired = -1, own, globalLimit = -1;
        private static ulong lastCount;
        private static float nextCheck;
        private static bool supported;

        public static int Count => pack == null ? 0 : pack.Textures.Count;

        /// <summary>Читает пакет из ресурсов DLL. false — перевод текстур недоступен (причина в журнале).</summary>
        public static bool Load()
        {
            supported = (SystemInfo.copyTextureSupport & CopyTextureSupport.Basic) != 0;
            if (!supported)
            {
                Warn("видеокарта не поддерживает копирование текстур (CopyTexture), надписи на текстурах останутся английскими");
                return false;
            }
            using (Stream s = typeof(TextureLocalizer).Assembly.GetManifestResourceStream(Resource))
            {
                if (s == null)
                {
                    Warn("в DLL нет " + Resource + ", надписи на текстурах останутся английскими");
                    return false;
                }
                pack = TexturePack.Read(s);
            }
            pinned = GCHandle.Alloc(pack.Data, GCHandleType.Pinned);
            foreach (TexturePack.Texture t in pack.Textures)
            {
                List<TexturePack.Texture> list;
                if (!byName.TryGetValue(t.Name, out list)) byName[t.Name] = list = new List<TexturePack.Texture>(1);
                list.Add(t);
            }
            return true;
        }

        /// <summary>-1 — оригинал; 0..3 — сочетание: бит 0 — кириллица названий, бит 1 — кириллица имён.</summary>
        public static void SetState(int combo)
        {
            if (pack == null || combo == desired) return;
            desired = combo;
            foreach (Target t in targets.Values) Enqueue(t);
        }

        /// <summary>Подключает текстуры, загруженные после прошлой проверки (сцены, предметы из Addressables).</summary>
        public static void Sweep()
        {
            if (pack == null) return;
            foreach (Texture2D tex in Resources.FindObjectsOfTypeAll<Texture2D>())
            {
                if (tex == null) continue;
                int id = tex.GetInstanceID();
                if (!seen.Add(id)) continue;
                List<TexturePack.Texture> list;
                if (!byName.TryGetValue(tex.name, out list)) continue;
                TexturePack.Texture entry = list.Find(e => e.Width == tex.width && e.Height == tex.height);
                if (entry == null) continue;
                if ((int)tex.format != entry.Format || tex.mipmapCount != Math.Max(1, entry.Mips))
                {
                    Warn(tex.name + ": формат или мипы изменились в игре (" + tex.format + ", " + tex.mipmapCount + "), надпись пропущена");
                    continue;
                }
                var target = new Target { Texture = tex, Entry = entry, Backups = new Texture2D[entry.Regions.Length], Patches = new Texture2D[entry.Regions.Length] };
                targets[id] = target;
                Enqueue(target);
            }
            lastCount = TextureCount();
        }

        /// <summary>Вызывается каждый кадр: доделывает очередь в пределах бюджета и раз в секунду ищет новые текстуры.</summary>
        public static void Tick()
        {
            if (pack == null) return;
            if (Time.unscaledTime >= nextCheck)
            {
                nextCheck = Time.unscaledTime + CheckInterval;
                CheckReloads();
                if (TextureCount() != lastCount) Sweep();
            }
            if (queue.Count == 0) return;
            watch.Restart();
            int requeue = queue.Count;
            while (queue.Count > 0 && requeue-- > 0 && watch.Elapsed.TotalMilliseconds < BudgetMs)
            {
                Target t = queue.Dequeue();
                queued.Remove(t);
                if (t.Texture == null)
                {
                    Forget(t);
                    continue;
                }
                if (!Process(t)) Enqueue(t);  // потоковая текстура ещё не догрузила полный размер
            }
        }

        private static void Enqueue(Target t)
        {
            if (!t.Failed && queued.Add(t)) queue.Enqueue(t);
        }

        // Счётчики загруженных текстур без своих: изменились — игра что-то подгрузила или выгрузила.
        private static ulong TextureCount() => Texture.nonStreamingTextureCount + Texture.streamingTextureCount - (ulong)Math.Max(0, own);

        /// <summary>
        /// Смена качества текстур перезагружает их с диска, потоковая текстура при смене уровня мипов создаётся заново —
        /// заплатки теряются. Тогда резервные копии сбрасываются, а заплатка накладывается снова.
        /// </summary>
        private static void CheckReloads()
        {
            int limit = QualitySettings.globalTextureMipmapLimit;
            bool all = globalLimit >= 0 && limit != globalLimit;
            globalLimit = limit;
            var gone = new List<int>();
            foreach (KeyValuePair<int, Target> pair in targets)
            {
                Target t = pair.Value;
                if (t.Texture == null)
                {
                    gone.Add(pair.Key);
                    continue;
                }
                bool reloaded = t.Applied >= 0 && (all || (t.Texture.streamingMipmaps && t.Texture.loadedMipmapLevel != t.Loaded));
                if (!reloaded) continue;
                DropCopies(t, t.Backups);
                t.Applied = -1;
                Enqueue(t);
            }
            foreach (int id in gone)
            {
                Forget(targets[id]);
                targets.Remove(id);
            }
        }

        private static bool Process(Target t)
        {
            if (t.Applied == desired) return true;
            Texture2D tex = t.Texture;
            try
            {
                if (t.Applied >= 0) Restore(t);
                if (desired < 0)
                {
                    if (tex.streamingMipmaps) tex.ClearRequestedMipmapLevel();
                    return true;
                }
                if (tex.streamingMipmaps)
                {
                    // Пока надпись наложена, текстура держится в полном размере: иначе подгрузка мипов вернёт оригинал.
                    tex.requestedMipmapLevel = 0;
                    if (tex.loadedMipmapLevel != 0) return false;
                }
                int limit = tex.mipmapCount > 1 ? tex.activeMipmapLimit : 0;
                TexturePack.Region[] regions = t.Entry.Regions;
                for (int i = 0; i < regions.Length; i++)
                {
                    TexturePack.Region r = regions[i];
                    if (r.Mip < limit || t.Backups[i] != null) continue;
                    Texture2D backup = Create(t, r.Width, r.Height, "backup");
                    backup.Apply(false, true);
                    Graphics.CopyTexture(tex, 0, r.Mip - limit, r.X, r.Y, r.Width, r.Height, backup, 0, 0, 0, 0);
                    t.Backups[i] = backup;
                }
                for (int i = 0; i < regions.Length; i++)
                {
                    TexturePack.Region r = regions[i];
                    if (r.Mip < limit || (r.Mask & (1 << desired)) == 0) continue;
                    Texture2D patch = t.Patches[i];
                    if (patch == null)
                    {
                        t.Patches[i] = patch = Create(t, r.Width, r.Height, "patch");
                        patch.LoadRawTextureData(pinned.AddrOfPinnedObject() + r.Offset, r.Length);
                        patch.Apply(false, true);
                    }
                    Graphics.CopyTexture(patch, 0, 0, 0, 0, r.Width, r.Height, tex, 0, r.Mip - limit, r.X, r.Y);
                }
                t.Applied = desired;
                t.Limit = limit;
                t.Loaded = tex.streamingMipmaps ? tex.loadedMipmapLevel : 0;
            }
            catch (Exception e)
            {
                t.Failed = true;
                RusMod.Instance?.Log.Error("надпись на текстуре " + tex.name + " пропущена", e);
            }
            return true;
        }

        private static void Restore(Target t)
        {
            TexturePack.Region[] regions = t.Entry.Regions;
            for (int i = regions.Length - 1; i >= 0; i--)
            {
                Texture2D backup = t.Backups[i];
                if (backup == null) continue;
                TexturePack.Region r = regions[i];
                Graphics.CopyTexture(backup, 0, 0, 0, 0, r.Width, r.Height, t.Texture, 0, r.Mip - t.Limit, r.X, r.Y);
            }
            t.Applied = -1;
        }

        private static Texture2D Create(Target t, int width, int height, string kind)
        {
            var tex = new Texture2D(width, height, (TextureFormat)t.Entry.Format, false, !t.Texture.isDataSRGB, true)
            {
                name = "ObenseuerRUS " + kind + " " + t.Entry.Name,
                hideFlags = HideFlags.HideAndDontSave,
            };
            own++;
            seen.Add(tex.GetInstanceID());
            return tex;
        }

        private static void DropCopies(Target t, Texture2D[] copies)
        {
            for (int i = 0; i < copies.Length; i++)
            {
                if (copies[i] == null) continue;
                Object.Destroy(copies[i]);
                copies[i] = null;
                own--;
            }
        }

        private static void Forget(Target t)
        {
            DropCopies(t, t.Backups);
            DropCopies(t, t.Patches);
        }

        private static void Warn(string message) => RusMod.Instance?.Log.Warn("надписи на текстурах: " + message);
    }
}
