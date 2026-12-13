find applications infrastructure .github -type f -name '*-secrets.*' ! -name '*.enc.*' | while IFS= read -r src; do
  prefix="${src%-secrets.*}"
  ext="${src##*-secrets.}"
  dst="${prefix}-secrets.enc.${ext}"
  sops --indent=2 --encrypt "$src" > "$dst"
done
