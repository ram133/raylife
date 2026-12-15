#!/usr/bin/env zsh
cat << 'GS' > Code.gs
function makeAllPrivateVideosPublic() {
  const ch = YouTube.Channels.list('contentDetails', { mine: true });
  if (!ch.items || !ch.items.length) return Logger.log('No channel found.');
  const uploadsId = ch.items[0].contentDetails.relatedPlaylists.uploads;
  let pageToken = '';
  let count = 0;
  do {
    const pl = YouTube.PlaylistItems.list('contentDetails', { playlistId: uploadsId, maxResults: 50, pageToken });
    const ids = pl.items.map(i => i.contentDetails.videoId);
    if (ids.length) {
      const vids = YouTube.Videos.list('status', { id: ids.join(',') });
      vids.items.forEach(v => {
        if (v.status.privacyStatus === 'private') {
          YouTube.Videos.update({ id: v.id, status: { privacyStatus: 'public' } }, 'status');
          count++;
          Logger.log('Public: https://youtu.be/' + v.id);
        }
      });
    }
    pageToken = pl.nextPageToken;
  } while (pageToken);
  Logger.log('Total updated: ' + count);
}
GS
clasp push -f
clasp run-function makeAllPrivateVideosPublic
clasp logs
