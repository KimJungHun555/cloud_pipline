import styled from "styled-components";


const ImageUploader = ({
                           selectedFile,
                           previewUrl,
                           onFileChange,
                       }) => {

    return (
        <Container>

            <Header>
                <div>
                    <SectionLabel>
                        IMAGE INPUT
                    </SectionLabel>

                    <Title>
                        음식 이미지 업로드
                    </Title>

                    <Description>
                        분석하고 싶은 음식 이미지를 선택해주세요.
                    </Description>
                </div>
            </Header>


            <UploadArea>

                {previewUrl ? (
                    <PreviewImage
                        src={previewUrl}
                        alt="업로드 이미지 미리보기"
                    />
                ) : (
                    <EmptyArea>

                        <UploadIcon>
                            +
                        </UploadIcon>

                        <EmptyTitle>
                            이미지를 선택해주세요
                        </EmptyTitle>

                        <EmptyDescription>
                            JPG, PNG, WEBP 파일을 업로드할 수 있습니다.
                        </EmptyDescription>

                    </EmptyArea>
                )}

            </UploadArea>


            <BottomArea>

                <FileLabel>

                    이미지 선택

                    <FileInput
                        type="file"
                        accept="image/*"
                        onChange={onFileChange}
                    />

                </FileLabel>


                {selectedFile && (

                    <FileInfo>

                        <FileStatus>
                            SELECTED
                        </FileStatus>

                        <FileName>
                            {selectedFile.name}
                        </FileName>

                    </FileInfo>

                )}

            </BottomArea>

        </Container>
    );
};


export default ImageUploader;


/* =================================
   Styled Components
================================= */

const Container = styled.section`
  width: 100%;
  box-sizing: border-box;

  padding: 28px;

  background: #171a21;

  border: 1px solid #292e39;
  border-radius: 18px;

  color: #f8fafc;

  box-shadow:
    0 12px 35px rgba(0, 0, 0, 0.2);
`;


const Header = styled.div`
  margin-bottom: 22px;
`;


const SectionLabel = styled.div`
  margin-bottom: 8px;

  color: #818cf8;

  font-size: 11px;
  font-weight: 700;

  letter-spacing: 1.4px;
`;


const Title = styled.h2`
  margin: 0;

  color: #f8fafc;

  font-size: 24px;
  font-weight: 700;
`;


const Description = styled.p`
  margin: 8px 0 0;

  color: #8b93a1;

  font-size: 14px;
`;


/* 이미지 영역 */

const UploadArea = styled.div`
  width: 100%;
  height: 320px;

  display: flex;
  align-items: center;
  justify-content: center;

  overflow: hidden;

  background: #10131a;

  border: 1px dashed #343a46;
  border-radius: 14px;
`;


const PreviewImage = styled.img`
  width: 100%;
  height: 100%;

  object-fit: contain;

  display: block;

  background: #10131a;
`;


/* 이미지가 없을 때 */

const EmptyArea = styled.div`
  display: flex;
  flex-direction: column;

  align-items: center;
  justify-content: center;

  text-align: center;
`;


const UploadIcon = styled.div`
  width: 52px;
  height: 52px;

  margin-bottom: 14px;

  display: flex;
  align-items: center;
  justify-content: center;

  background: #222634;

  border: 1px solid #343a46;
  border-radius: 14px;

  color: #818cf8;

  font-size: 28px;
  font-weight: 300;
`;


const EmptyTitle = styled.div`
  color: #d9dee7;

  font-size: 15px;
  font-weight: 600;
`;


const EmptyDescription = styled.div`
  margin-top: 7px;

  color: #6f7785;

  font-size: 12px;
`;


/* 하단 */

const BottomArea = styled.div`
  margin-top: 16px;

  display: flex;
  align-items: center;

  gap: 16px;
`;


const FileLabel = styled.label`
  flex-shrink: 0;

  padding: 11px 18px;

  background: #6366f1;
  color: #ffffff;

  border-radius: 9px;

  font-size: 14px;
  font-weight: 600;

  cursor: pointer;

  transition: 0.2s;

  &:hover {
    background: #4f46e5;
  }
`;


const FileInput = styled.input`
  display: none;
`;


const FileInfo = styled.div`
  min-width: 0;

  display: flex;
  align-items: center;

  gap: 10px;
`;


const FileStatus = styled.span`
  padding: 5px 8px;

  background: #222634;

  border: 1px solid #303645;
  border-radius: 6px;

  color: #818cf8;

  font-size: 9px;
  font-weight: 700;

  letter-spacing: 0.7px;
`;


const FileName = styled.div`
  min-width: 0;

  color: #9ca3af;

  font-size: 13px;

  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
`;