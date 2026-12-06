using System;
using System.Collections.Generic;
using System.IO;
using System.IO.Compression;
using System.Text;

namespace ObenseuerRUS.Core
{
    /// <summary>
    /// Пакет русских надписей для текстур (textures.bin, его пишет tools/textures/render.py).
    /// В пакете нет текстур игры: только изменённые прямоугольники каждого уровня мипов в родном формате текстуры.
    /// Формат (после «сырого» deflate, little-endian): "ORTX", u16 версия, u32 число текстур; у текстуры —
    /// u16+UTF-8 имя, u16 ширина, u16 высота, i32 TextureFormat Unity, u8 число мипов, u16 число областей;
    /// у области — u8 маска сочетаний настроек, u8 мип, u16 x, u16 y (от нижнего края, как в Unity), u16 w, u16 h, u32 длина, данные.
    /// </summary>
    public sealed class TexturePack
    {
        public const int Version = 1;
        // Unity TextureFormat
        public const int RGB24 = 3, RGBA32 = 4, ARGB32 = 5, DXT1 = 10, DXT5 = 12, BC7 = 25;

        public sealed class Region
        {
            /// <summary>Бит i — область рисуется при сочетании i: i &amp; 1 — кириллица названий, i &amp; 2 — кириллица имён.</summary>
            public byte Mask;
            public byte Mip;
            public ushort X, Y, Width, Height;
            public int Offset, Length;
        }

        public sealed class Texture
        {
            public string Name;
            public int Width, Height, Format, Mips;
            public Region[] Regions;
        }

        /// <summary>Распакованные данные: области ссылаются на них через Offset/Length.</summary>
        public byte[] Data;
        public readonly List<Texture> Textures = new List<Texture>();

        public static TexturePack Read(Stream deflated)
        {
            var raw = new MemoryStream();
            using (var inflate = new DeflateStream(deflated, CompressionMode.Decompress, true)) inflate.CopyTo(raw);
            var pack = new TexturePack { Data = raw.ToArray() };
            var r = new BinaryReader(new MemoryStream(pack.Data), Encoding.UTF8);
            if (Encoding.ASCII.GetString(r.ReadBytes(4)) != "ORTX") throw new InvalidDataException("не пакет текстур");
            int version = r.ReadUInt16();
            if (version != Version) throw new InvalidDataException("версия пакета текстур " + version + ", ожидалась " + Version);
            uint count = r.ReadUInt32();
            for (uint i = 0; i < count; i++)
            {
                var t = new Texture
                {
                    Name = Encoding.UTF8.GetString(r.ReadBytes(r.ReadUInt16())),
                    Width = r.ReadUInt16(),
                    Height = r.ReadUInt16(),
                    Format = r.ReadInt32(),
                    Mips = r.ReadByte(),
                };
                t.Regions = new Region[r.ReadUInt16()];
                for (int k = 0; k < t.Regions.Length; k++)
                {
                    var g = new Region
                    {
                        Mask = r.ReadByte(),
                        Mip = r.ReadByte(),
                        X = r.ReadUInt16(),
                        Y = r.ReadUInt16(),
                        Width = r.ReadUInt16(),
                        Height = r.ReadUInt16(),
                        Length = checked((int)r.ReadUInt32()),
                    };
                    g.Offset = checked((int)r.BaseStream.Position);
                    r.BaseStream.Position += g.Length;
                    if (r.BaseStream.Position > pack.Data.Length) throw new InvalidDataException(t.Name + ": область выходит за конец пакета");
                    string problem = Check(t, g);
                    if (problem != null) throw new InvalidDataException(t.Name + ": " + problem);
                    t.Regions[k] = g;
                }
                pack.Textures.Add(t);
            }
            return pack;
        }

        /// <summary>Байт на область в формате текстуры (как ждёт Texture2D.LoadRawTextureData) или -1 для неизвестного формата.</summary>
        public static int ByteSize(int format, int width, int height)
        {
            int bw = (width + 3) / 4, bh = (height + 3) / 4;
            switch (format)
            {
                case RGB24: return width * height * 3;
                case RGBA32:
                case ARGB32: return width * height * 4;
                case DXT1: return bw * bh * 8;
                case DXT5:
                case BC7: return bw * bh * 16;
                default: return -1;
            }
        }

        public static bool IsBlockFormat(int format) => format == DXT1 || format == DXT5 || format == BC7;

        private static string Check(Texture t, Region g)
        {
            int size = ByteSize(t.Format, g.Width, g.Height);
            if (size < 0) return "формат " + t.Format + " не поддерживается";
            if (size != g.Length) return "мип " + g.Mip + ": " + g.Length + " байт вместо " + size;
            if (g.Mip >= Math.Max(1, t.Mips)) return "мип " + g.Mip + " больше числа мипов " + t.Mips;
            int mw = Math.Max(1, t.Width >> g.Mip), mh = Math.Max(1, t.Height >> g.Mip);
            if (g.Width == 0 || g.Height == 0 || g.X + g.Width > mw || g.Y + g.Height > mh) return "область вне мипа " + g.Mip;
            if (IsBlockFormat(t.Format) && (g.X % 4 != 0 || g.Y % 4 != 0 || g.Width % 4 != 0 || g.Height % 4 != 0)) return "область не выровнена по блокам 4x4";
            if (g.Mask == 0 || g.Mask > 15) return "пустая маска сочетаний";
            return null;
        }
    }
}
