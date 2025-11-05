"""
BlockArray Module - 3D sparse array using Ignition tags
Provides efficient 3D data structure with tag-based persistence
"""


class BlockArray:
    """3D sparse array with tag-based storage"""

    def __init__(self, tag_provider="default", base_path="KONOMI/BA/Grid"):
        """
        Initialize BlockArray

        Args:
            tag_provider: Tag provider name
            base_path: Base path for grid tags
        """
        self.tag_provider = tag_provider
        self.base_path = base_path
        self.cache = {}
        self.dirty = set()

    def _get_tag_path(self, x, y, z):
        """Generate tag path for coordinates"""
        return "[%s]%s/%d/%d/%d" % (self.tag_provider, self.base_path, x, y, z)

    def set(self, x, y, z, value):
        """
        Set value at coordinates

        Args:
            x, y, z: 3D coordinates
            value: Value to set

        Returns:
            bool: Success status
        """
        try:
            path = self._get_tag_path(x, y, z)
            system.tag.writeBlocking([path], [value])

            # Update cache
            self.cache[(x, y, z)] = value
            self.dirty.add((x, y, z))

            return True
        except Exception as e:
            print("BlockArray.set error: %s" % str(e))
            return False

    def get(self, x, y, z, default=None):
        """
        Get value at coordinates

        Args:
            x, y, z: 3D coordinates
            default: Default value if not found

        Returns:
            Value at coordinates or default
        """
        # Check cache first
        if (x, y, z) in self.cache:
            return self.cache[(x, y, z)]

        try:
            path = self._get_tag_path(x, y, z)
            qv = system.tag.readBlocking([path])[0]

            if qv.quality.isGood():
                value = qv.value
                self.cache[(x, y, z)] = value
                return value
            else:
                return default
        except:
            return default

    def set_batch(self, coords_values):
        """
        Set multiple values in batch

        Args:
            coords_values: List of ((x,y,z), value) tuples

        Returns:
            Number of successful writes
        """
        if not coords_values:
            return 0

        paths = []
        values = []

        for (x, y, z), value in coords_values:
            paths.append(self._get_tag_path(x, y, z))
            values.append(value)
            self.cache[(x, y, z)] = value
            self.dirty.add((x, y, z))

        try:
            system.tag.writeBlocking(paths, values)
            return len(paths)
        except Exception as e:
            print("BlockArray.set_batch error: %s" % str(e))
            return 0

    def get_batch(self, coords):
        """
        Get multiple values in batch

        Args:
            coords: List of (x,y,z) tuples

        Returns:
            List of values
        """
        if not coords:
            return []

        # Check cache first
        uncached = []
        uncached_indices = []
        results = [None] * len(coords)

        for i, (x, y, z) in enumerate(coords):
            if (x, y, z) in self.cache:
                results[i] = self.cache[(x, y, z)]
            else:
                uncached.append((x, y, z))
                uncached_indices.append(i)

        # Read uncached values
        if uncached:
            paths = [self._get_tag_path(x, y, z) for x, y, z in uncached]
            try:
                qvs = system.tag.readBlocking(paths)
                for i, qv in enumerate(qvs):
                    if qv.quality.isGood():
                        coord = uncached[i]
                        value = qv.value
                        self.cache[coord] = value
                        results[uncached_indices[i]] = value
            except:
                pass

        return results

    def exists(self, x, y, z):
        """Check if coordinate exists"""
        return self.get(x, y, z) is not None

    def delete(self, x, y, z):
        """Delete value at coordinates"""
        try:
            path = self._get_tag_path(x, y, z)
            system.tag.writeBlocking([path], [None])

            if (x, y, z) in self.cache:
                del self.cache[(x, y, z)]
            if (x, y, z) in self.dirty:
                self.dirty.remove((x, y, z))

            return True
        except:
            return False

    def clear_cache(self):
        """Clear local cache"""
        self.cache.clear()
        self.dirty.clear()

    def get_region(self, x_range, y_range, z_range):
        """
        Get values in a 3D region

        Args:
            x_range: (x_min, x_max) tuple
            y_range: (y_min, y_max) tuple
            z_range: (z_min, z_max) tuple

        Returns:
            Dict of {(x,y,z): value}
        """
        coords = []
        for x in range(x_range[0], x_range[1] + 1):
            for y in range(y_range[0], y_range[1] + 1):
                for z in range(z_range[0], z_range[1] + 1):
                    coords.append((x, y, z))

        values = self.get_batch(coords)
        result = {}
        for coord, value in zip(coords, values):
            if value is not None:
                result[coord] = value

        return result

    def set_region(self, x_range, y_range, z_range, value):
        """
        Set all values in a region to same value

        Args:
            x_range: (x_min, x_max) tuple
            y_range: (y_min, y_max) tuple
            z_range: (z_min, z_max) tuple
            value: Value to set

        Returns:
            Number of cells set
        """
        coords_values = []
        for x in range(x_range[0], x_range[1] + 1):
            for y in range(y_range[0], y_range[1] + 1):
                for z in range(z_range[0], z_range[1] + 1):
                    coords_values.append(((x, y, z), value))

        return self.set_batch(coords_values)

    def get_stats(self):
        """Get array statistics"""
        return {
            "cached_cells": len(self.cache),
            "dirty_cells": len(self.dirty),
            "tag_provider": self.tag_provider,
            "base_path": self.base_path
        }


# Global instance
_blockarray_instance = None


def get_blockarray():
    """Get or create global BlockArray instance"""
    global _blockarray_instance
    if _blockarray_instance is None:
        _blockarray_instance = BlockArray()
    return _blockarray_instance


def set(x, y, z, value):
    """Convenience function to set value"""
    return get_blockarray().set(x, y, z, value)


def get(x, y, z, default=None):
    """Convenience function to get value"""
    return get_blockarray().get(x, y, z, default)
