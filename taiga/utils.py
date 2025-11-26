def urljoin(*parts):
    return "/".join(part.replace("/", "") for part in parts)
